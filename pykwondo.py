#
# pykwondo.py - classes to represent students, training and gym
#               in kickboxing simulation.
#

import random


# ----- #
# Ranks #
# ----- #

class Ranks():
    """The belt system: belt names in order and a success chance for each"""

    def __init__(self):
        # All three lists are in rank order, lowest belt first
        self.names = ['White', 'Yellow', 'Green', 'Blue', 'Black']
        self.chances = [0.60, 0.65, 0.70, 0.80, 0.90]
        self.colours = ['white', 'yellow', 'seagreen', 'blue', 'black']

    def is_valid(self, rank):
        """Returns True if rank is one of the belt names"""
        return rank in self.names

    def get_level(self, rank):
        """Returns the level of a rank, 0 for the lowest belt

        The rank must be a real belt name, so check is_valid() first
        """
        return self.names.index(rank)

    def get_chance(self, rank):
        """Returns the chance (0 to 1) of performing a move correctly"""
        return self.chances[self.get_level(rank)]

    def get_colour(self, rank):
        """Returns the matplotlib colour used to plot a rank"""
        return self.colours[self.get_level(rank)]

    def is_at_least(self, rank, minimum):
        """Returns True if rank is the minimum rank or higher"""
        return self.get_level(rank) >= self.get_level(minimum)

    def next_rank(self, rank):
        """Returns the next belt up, or the same belt if already highest"""
        level = self.get_level(rank)
        if level < len(self.names) - 1:
            level = level + 1
        return self.names[level]


# ----------------- #
# Gym Visualisation #
# ----------------- #

class Zone():
    """A rectangular area of the gym floor"""

    def __init__(self, name, colour, row_min, row_max, col_min, col_max):
        self.name = name
        self.colour = colour        # Matplotlib colour of the floor
        self.row_min = row_min      # First row of the zone
        self.row_max = row_max      # Last row of the zone
        self.col_min = col_min      # First column of the zone
        self.col_max = col_max      # Last column of the zone

    def __str__(self):
        """Returns key object information as a string"""
        return (f"{self.name}: rows {self.row_min}-{self.row_max}, "
                f"columns {self.col_min}-{self.col_max}")

    def contains(self, position):
        """Returns True if the (row, col) position is inside the zone"""
        row = position[0]
        col = position[1]
        inside_rows = self.row_min <= row <= self.row_max
        inside_cols = self.col_min <= col <= self.col_max
        return inside_rows and inside_cols

    def get_height(self):
        """Returns the number of rows in the zone"""
        return self.row_max - self.row_min + 1

    def get_width(self):
        """Returns the number of columns in the zone"""
        return self.col_max - self.col_min + 1

    def get_centre(self):
        """Returns the (row, col) position in the middle of the zone"""
        row = (self.row_min + self.row_max) // 2
        col = (self.col_min + self.col_max) // 2
        return (row, col)


class Gym():
    """The gym for one class: floor, zones, Master, ranks and timestep"""

    def __init__(self, floor, zones, master, ranks):
        self.floor = floor          # Array of floor colours for plotting
        self.zones = zones          # List of Zone objects
        self.master = master        # The Master who runs the class
        self.ranks = ranks          # The Ranks belt system
        self.timestep = 0           # Timesteps run so far
        self.skip = 1               # Draw every skip-th timestep
        self.wandering = True       # Waiting students shuffle about

    def get_zone(self, name):
        """Returns the zone with the given name, or None if not found"""
        found = None
        for zone in self.zones:
            if zone.name == name:
                found = zone
        return found


# ---------- #
# Activities #
# ---------- #

class Activity():
    """One part of the class, e.g. sparring, and who can take part"""

    def __init__(self, name, min_rank, zone_name):
        self.name = name
        self.min_rank = min_rank    # Lowest belt that can take part
        self.zone_name = zone_name  # Name of the zone it takes place in

    def __str__(self):
        """Returns key object information as a string"""
        return f"{self.name}: {self.min_rank} and above, {self.zone_name}"

    def can_join(self, student, ranks):
        """Returns True if the student's rank is high enough to take part"""
        return ranks.is_at_least(student.get_rank(), self.min_rank)


# ------ #
# People #
# ------ #

class Person():
    """Anyone on the floor: has a name, position, direction and target"""

    def __init__(self, name, position=(0, 0), direction='N'):
        self.name = name
        self.position = position        # (row, col) tuple
        self.direction = direction      # N, S, E, W
        self.target = None              # (row, col) to walk to

    def get_pos(self):
        """Returns the position tuple"""
        return self.position

    def set_pos(self, position):
        """Updates the position, position is a (row, col) tuple"""
        self.position = position

    def face(self, direction):
        """Turns to face a compass direction"""
        self.direction = direction

    def next_pos(self, direction):
        """Returns the (row, col) one cell away in a compass direction"""
        row = self.position[0]
        col = self.position[1]
        # North is up the plot, towards row 0
        if direction == 'N':
            row = row - 1
        elif direction == 'S':
            row = row + 1
        elif direction == 'E':
            col = col + 1
        elif direction == 'W':
            col = col - 1
        return (row, col)

    def step(self, direction):
        """Faces a compass direction and moves one cell that way"""
        self.position = self.next_pos(direction)
        self.direction = direction

    def set_target(self, target):
        """Sets the (row, col) tuple to move towards"""
        self.target = target

    def at_target(self):
        """Returns True if standing on the target"""
        return self.position == self.target

    def step_to_target(self):
        """Moves one cell towards the target, facing the way it moves

        Fixes the row first, then the column. Does nothing if there is
        no target or it has already arrived
        """
        if self.target is not None:
            row = self.position[0]
            col = self.position[1]
            target_row = self.target[0]
            target_col = self.target[1]
            if row > target_row:
                self.step('N')
            elif row < target_row:
                self.step('S')
            elif col < target_col:
                self.step('E')
            elif col > target_col:
                self.step('W')


class Student(Person):
    """A student: Person with a belt rank, a state and scores"""

    def __init__(self, name, rank, position=(0, 0), direction='N'):
        super().__init__(name, position, direction)
        self.rank = rank            # Rank colour, e.g. 'White'
        self.start_rank = rank      # Rank colour at the start of the class
        self.state = 'Waiting'      # 'Waiting', 'Queueing' or 'Active'
        self.correct_moves = 0      # Moves performed correctly
        self.total_moves = 0        # All moves attempted
        self.sparring_points = 0    # Points scored in sparring
        self.sparring_rounds = 0    # Sparring rounds taken part in
        self.points_max = 0         # Most sparring points they could have
        self.squatting = False      # True while down in a squat
        self.promoted = False       # True if promoted at grading

    def __str__(self):
        """Returns key object information as a string"""
        return f"{self.name} ({self.rank}, {self.state}) at {self.position}"

    def get_rank(self):
        """Returns the string holding the rank"""
        return self.rank

    def promote(self, new_rank):
        """Moves the student up to a new rank"""
        self.rank = new_rank
        self.promoted = True

    def set_state(self, state):
        """Updates the state: 'Waiting', 'Queueing' or 'Active'"""
        self.state = state

    def random_step(self, zone, directions):
        """Moves one cell in a random direction, staying inside zone

        directions is the list to choose from, e.g. ['E', 'W']
        """
        direction = random.choice(directions)
        if zone.contains(self.next_pos(direction)):
            self.step(direction)

    def record_move(self, correct):
        """Counts one attempted move, correct is True or False"""
        self.total_moves = self.total_moves + 1
        if correct:
            self.correct_moves = self.correct_moves + 1

    def attempt_move(self, chance):
        """Tries one move and counts it, chance is from 0 to 1

        The move is correct if a random number from 0 to 1 is below chance
        """
        correct = random.random() < chance
        self.record_move(correct)
        return correct

    def add_sparring_points(self, points):
        """Adds points to the sparring score"""
        self.sparring_points = self.sparring_points + points

    def spar_round(self, chance, points):
        """Counts one sparring round worth points, chance is from 0 to 1

        The student scores the points if a random number is below chance
        """
        self.sparring_rounds = self.sparring_rounds + 1
        self.points_max = self.points_max + points
        if random.random() < chance:
            self.add_sparring_points(points)

    def get_accuracy(self):
        """Returns correct moves / total moves, or 0.0 if no moves yet"""
        accuracy = 0.0
        if self.total_moves > 0:
            accuracy = self.correct_moves / self.total_moves
        return accuracy


class Master(Person):
    """The teacher: Person who always faces south, towards the students"""

    def __init__(self, name, position=(0, 0)):
        super().__init__(name, position, 'S')

    def __str__(self):
        """Returns key object information as a string"""
        return f"{self.name} (Master) at {self.position}"
