#
# pySim.py - kickboxing class simulation
#

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
from pykwondo import Ranks, Zone, Gym, Activity, Student, Master
from pySummary import show_summary


# ----------------- #
# Gym visualisation #
# ----------------- #

def make_zones():
    """Returns a list of the four zones of the gym floor"""
    # Zone(name, colour, first row, last row, first column, last column)

    main_floor = Zone('Main floor', '#DCEBFA', 0, 15, 0, 19)
    technique_area = Zone('Technique area', '#DDF2DD', 0, 7, 20, 39)
    sparring_ring = Zone('Sparring ring', '#F6EEDA', 8, 15, 20, 39)
    waiting_area = Zone('Waiting', '#EBEBEB', 16, 19, 0, 39)
    return [main_floor, technique_area, sparring_ring, waiting_area]


def make_floor(zones, rows, columns):
    """Returns a rows x columns array holding the colour of each cell"""
    # Each cell holds three numbers (red, green, blue), white to start

    floor = np.ones((rows, columns, 3))
    for zone in zones:
        colour = mcolors.to_rgb(zone.colour)
        floor[zone.row_min:zone.row_max + 1,
              zone.col_min:zone.col_max + 1] = colour
    return floor


# -------- #
# Students #
# -------- #

def load_students(filename, ranks, max_students):
    """Returns a list of Students read from a file of name,rank lines"""
    lines = []
    try:
        with open(filename, 'r') as file:
            lines = file.readlines()
    except FileNotFoundError:
        print('File not found:', filename)

    students = []
    # lines[1:] skips the heading line at the top of the file
    for line in lines[1:]:
        text = line.strip()
        parts = text.split(',')
        if text == '':
            print('Skipped an empty line')
        elif len(parts) != 2:
            print('Skipped a line that is not name,rank:', text)
        elif not ranks.is_valid(parts[1]):
            print('Skipped', parts[0], '- unknown rank:', parts[1])
        elif len(students) >= max_students:
            print('Skipped', parts[0], '- the class is full')
        else:
            students.append(Student(parts[0], parts[1]))

    return students


def sort_by_rank(students, ranks):
    """Returns the students in rank order, lowest belt first"""
    ordered = []
    for name in ranks.names:
        for student in students:
            if student.get_rank() == name:
                ordered.append(student)
    return ordered


def split_students(students, activity, ranks):
    """Returns two lists: students who can join the activity, and the rest"""
    joining = []
    resting = []
    for student in students:
        if activity.can_join(student, ranks):
            joining.append(student)
        else:
            resting.append(student)
    return joining, resting


# --------- #
# Positions #
# --------- #

def zone_spots(zone, count, row_offset, col_offset, col_gap):
    """Returns a list of count (row, col) spots spread along rows of a zone

    The first spot is row_offset rows and col_offset columns in from
    the top left corner of the zone, and spots are col_gap columns apart
    """
    first_col = zone.col_min + col_offset
    row = zone.row_min + row_offset
    col = first_col
    spots = []
    for i in range(count):
        spots.append((row, col))
        col += col_gap
        # Start a new row when this one is full
        if col > zone.col_max - 1:
            col = first_col
            row += 2
    return spots


def place_at_spots(students, spots, direction):
    """Puts each student straight onto a spot, all facing direction"""
    for i in range(len(students)):
        students[i].set_pos(spots[i])
        students[i].face(direction)


def send_to_spots(students, spots, state):
    """Gives each student a spot to walk to and a new state"""
    for i in range(len(students)):
        students[i].set_target(spots[i])
        students[i].set_state(state)


def all_at_target(people):
    """Returns True if every person has reached their target"""
    arrived = 0
    for person in people:
        if person.at_target():
            arrived += 1
    return arrived == len(people)


def master_spot(zone):
    """Returns the (row, col) where the Master stands: top middle of zone"""
    centre = zone.get_centre()
    return (zone.row_min, centre[1])


def loop_path(zone, row_margin, col_margin):
    """Returns the cells of a rectangle loop inside a zone, in jogging order

    The loop is row_margin cells in from the top and bottom of the zone
    and col_margin cells in from the sides. It goes clockwise, starting
    at its top left corner
    """
    top = zone.row_min + row_margin
    bottom = zone.row_max - row_margin
    left = zone.col_min + col_margin
    right = zone.col_max - col_margin
    path = []
    for col in range(left, right):
        path.append((top, col))
    for row in range(top, bottom):
        path.append((row, right))
    for col in range(right, left, -1):
        path.append((bottom, col))
    for row in range(bottom, top, -1):
        path.append((row, left))
    return path


# -------- #
# Plotting #
# -------- #

def plot_floor(ax, floor, zones):
    """Draws the coloured floor and the name of each zone"""
    ax.imshow(floor)
    for zone in zones:
        # Matplotlib takes the column (x) first, then the row (y)
        ax.text(zone.col_min, zone.row_min, zone.name,
                ha='left', va='top', fontsize=9, fontweight='bold')

    # Fix the view on the floor so it does not resize as students move
    # The row limits are bottom first, so row 0 stays at the top
    rows = floor.shape[0]
    cols = floor.shape[1]
    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(rows - 0.5, -0.5)


def get_state_colour(state):
    """Returns the outline colour that shows a student's state"""
    colours = {'Waiting': 'grey', 'Queueing': 'orange', 'Active': 'limegreen'}
    return colours[state]


def get_direction_step(direction):
    """Returns the (row, col) change for one step in a direction"""
    steps = {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}
    return steps[direction]


def plot_arrow(ax, position, direction, colour):
    """Draws an arrow from a position towards the facing direction"""
    row, col = position
    row_step, col_step = get_direction_step(direction)
    ax.arrow(col, row, col_step * 0.9, row_step * 0.9, color=colour,
             head_width=0.3, length_includes_head=True, zorder=3)


def plot_student(ax, student, ranks):
    """Draws a student: belt colour circle, state outline, arrow, name"""
    row, col = student.get_pos()
    # A squatting student is drawn as a smaller circle
    size = 120
    if student.squatting:
        size = 40
    ax.scatter(col, row, s=size, c=ranks.get_colour(student.get_rank()),
               edgecolors=get_state_colour(student.state), linewidth=2.5,
               zorder=2)
    plot_arrow(ax, student.get_pos(), student.direction, 'black')
    ax.text(col, row + 0.6, student.name, ha='center', va='top', fontsize=7)


def plot_master(ax, master):
    """Draws the Master: black star, yellow outline, red arrow, name"""
    row, col = master.get_pos()
    ax.scatter(col, row, s=500, marker='*', c='black', edgecolors='gold',
               linewidth=1.4, zorder=2)
    plot_arrow(ax, master.get_pos(), master.direction, 'red')
    ax.text(col + 0.8, row, master.name, ha='left', va='center',
            fontsize=8)


def count_state(students, state):
    """Returns how many students are in the given state"""
    c = 0
    for student in students:
        if student.state == state:
            c += 1
    return c


def plot_info(ax, activity, details, students):
    """Writes the activity and the number of students in each state"""
    # The panel has no axes, positions go from 0 to 1 across and up
    ax.axis('off')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.text(0, 1.0, 'Activity: ' + activity, va='top', fontweight='bold')
    ax.text(0, 0.94, details, va='top')
    height = 0.84
    for state in ['Waiting', 'Queueing', 'Active']:
        c = count_state(students, state)
        ax.text(0, height, state + ': ' + str(c), va='top')
        height = height - 0.05


def plot_belt_legend(ax, ranks, top):
    """Draws a circle and name for each belt, starting at height top"""
    ax.text(0, top, 'Belt rank', va='center', fontweight='bold')
    height = top
    for name in ranks.names:
        height = height - 0.045
        ax.scatter(0.06, height, s=80, c=ranks.get_colour(name),
                   edgecolors='black', linewidth=1)
        ax.text(0.16, height, name, va='center')


def plot_state_legend(ax, top):
    """Draws the state outlines, the Master and the arrow key"""
    ax.text(0, top, 'State', va='center', fontweight='bold')
    height = top
    for state in ['Waiting', 'Queueing', 'Active']:
        height -= 0.045
        ax.scatter(0.06, height, s=80, c='white',
                   edgecolors=get_state_colour(state), linewidth=2.5)
        ax.text(0.16, height, state, va='center')
    height -= 0.045
    ax.scatter(0.06, height, s=200, marker='*', c='black', edgecolors='gold',
               linewidth=1.4)
    ax.text(0.16, height, 'Master', va='center')
    height -= 0.045
    ax.text(0.06, height, '\u2192', ha='center', va='center', fontsize=14)
    ax.text(0.16, height, 'Facing direction', va='center')


def plot_gym(axes, gym, students, title, activity, details):
    """Clears both plots and redraws the whole gym for one timestep"""
    ax_floor = axes[0]
    ax_info = axes[1]
    ax_floor.clear()
    ax_info.clear()

    plot_floor(ax_floor, gym.floor, gym.zones)
    ax_floor.set_title(title)

    for student in students:
        plot_student(ax_floor, student, gym.ranks)
    plot_master(ax_floor, gym.master)

    plot_info(ax_info, activity, details, students)
    plot_belt_legend(ax_info, gym.ranks, 0.65)
    plot_state_legend(ax_info, 0.35)


# --------------- #
# Class structure #
# --------------- #

def make_activities():
    """Returns the activities of one class, in the order they run"""
    # Activity(name, lowest rank that can join, zone it takes place in)
    warmup = Activity('Warmup', 'White', 'Main floor')
    technique = Activity('Technique practice', 'White', 'Technique area')
    combo = Activity('Combo', 'Yellow', 'Technique area')
    sparring = Activity('Sparring', 'Green', 'Sparring ring')
    grading = Activity('Grading', 'White', 'Main floor')
    return [warmup, technique, combo, sparring, grading]


def move_waiting(gym, students):
    """Moves the Waiting students one step

    They walk to their waiting spot, and once there they shuffle east
    or west while gym.wandering is True
    """
    waiting_area = gym.get_zone('Waiting')

    # A slightly narrower area, so the arrows stay on the floor
    wander_area = Zone('Wander', waiting_area.colour,
                       waiting_area.row_min, waiting_area.row_max,
                       waiting_area.col_min + 4, waiting_area.col_max - 1)

    for student in students:
        if student.state == 'Waiting':
            if not student.at_target():
                student.step_to_target()
            elif gym.wandering:
                student.random_step(wander_area, ['E', 'W'])
                student.set_target(student.get_pos())


def show_gym(axes, gym, students, title, activity, details, speed):
    """Runs one timestep: waiting students move, then it is drawn

    The drawing stays on screen for speed seconds. At the fast display
    speed only every gym.skip-th timestep is drawn
    """
    move_waiting(gym, students)
    gym.timestep += 1
    if gym.timestep % gym.skip == 0:
        plot_gym(axes, gym, students, title, activity, details)
        plt.pause(speed)


def walk_to_targets(axes, gym, students, title, activity, details, speed):
    """Walks the Master and the students taking part to their targets

    Waiting students are moved by show_gym, so the activity can start
    without waiting for them to reach the waiting area
    """
    walkers = [gym.master]
    for student in students:
        if student.state != 'Waiting':
            walkers.append(student)
    while not all_at_target(walkers):
        for person in walkers:
            person.step_to_target()
        show_gym(axes, gym, students, title, activity, details, speed)
    # The Master turns back to face the students
    gym.master.face('S')


def start_activity(axes, gym, students, activity, title, first_row,
                   speed):
    """Gets an activity ready and returns the students taking part

    Students whose rank is too low go to wait, the rest line up in the
    zone of the activity with the Master. The front line is first_row
    rows down from the top of the zone
    """
    joining, resting = split_students(students, activity, gym.ranks)

    # Students whose rank is too low walk to the waiting area
    waiting_area = gym.get_zone('Waiting')
    spots = zone_spots(waiting_area, len(resting), 0, 4, 2)
    send_to_spots(resting, spots, 'Waiting')

    # The others queue up in the zone of the activity
    activity_zone = gym.get_zone(activity.zone_name)
    spots = zone_spots(activity_zone, len(joining), first_row, 2, 2)
    send_to_spots(joining, spots, 'Queueing')
    gym.master.set_target(master_spot(activity_zone))
    walk_to_targets(axes, gym, students, title, activity.name,
                    'Students are taking their places', speed)

    # Everyone is in place, so the activity starts
    for student in joining:
        student.set_state('Active')
        student.face('N')
    return joining


def run_briefing(axes, gym, students, title, timesteps, speed):
    """Class briefing: students stand lined up while the Master talks"""
    for student in students:
        student.set_state('Queueing')
    for timestep in range(timesteps):
        show_gym(axes, gym, students, title, 'Class briefing',
                 'The Master explains the class', speed)


def run_warmup(axes, gym, students, activity, title, laps, speed):
    """Warmup: jog round a loop, line up by rank, then three moves"""
    name = activity.name
    zone = gym.get_zone(activity.zone_name)
    gym.master.set_target(master_spot(zone))

    # Jog: students spread out along the loop, then follow each other
    path = loop_path(zone, 2, 2)
    gap = len(path) // (len(students) + 1)
    if gap < 1:
        gap = 1
    for i in range(len(students)):
        students[i].set_target(path[(i * gap) % len(path)])
        students[i].set_state('Queueing')

    walk_to_targets(axes, gym, students, title, name,
                    'Lining up for a jog', speed)

    for student in students:
        student.set_state('Active')

    # jog_cells - the cells in each timestep
    jog_cells = 4
    cells_done = 0
    for timestep in range(laps * len(path) // jog_cells):
        for hop in range(jog_cells):
            cells_done += 1
            # Each student's next target is the next cell along the loop
            for i in range(len(students)):
                next_cell = path[(i * gap + cells_done) % len(path)]
                students[i].set_target(next_cell)
                students[i].step_to_target()
        show_gym(axes, gym, students, title, name, 'Jogging', speed)

    # Line up in rank order, lowest belts nearest the Master
    ordered = sort_by_rank(students, gym.ranks)
    spots = zone_spots(zone, len(ordered), 3, 2, 3)
    send_to_spots(ordered, spots, 'Queueing')
    walk_to_targets(axes, gym, students, title, name,
                    'Lining up in rank order', speed)
    for student in students:
        student.set_state('Active')
        student.face('N')

    # Boxer's bounce: one step forward, one step back, twice
    for repeat in range(2):
        for student in students:
            student.step('N')
        show_gym(axes, gym, students, title, name, "Boxer's bounce", speed)
        for student in students:
            student.set_pos(student.next_pos('S'))
        show_gym(axes, gym, students, title, name, "Boxer's bounce", speed)

    # Leg swings: turn right (east), then left (west), twice
    for repeat in range(2):
        for direction in ['E', 'W']:
            for student in students:
                student.face(direction)
            show_gym(axes, gym, students, title, name, 'Leg swings', speed)
    for student in students:
        student.face('N')

    # Sumo squats: down (small circle), then up, twice
    for repeat in range(2):
        for squatting in [True, False]:
            for student in students:
                student.squatting = squatting
            show_gym(axes, gym, students, title, name, 'Sumo squats', speed)


def run_technique(axes, gym, students, activity, title, speed):
    """Technique practice: four moves, each one scored for every student"""
    joining = start_activity(axes, gym, students, activity, title, 2,
                             speed)
    for move in ['Jab', 'Cross', 'Side kick', 'Round kick']:

        # Timestep 1: step forward to strike, and score the move
        for student in joining:
            student.step('N')
            rank = student.get_rank()
            chance = gym.ranks.get_chance(rank)
            student.attempt_move(chance)              # Draws a random number
        show_gym(axes, gym, students, title, activity.name, move, speed)

        # Timestep 2: step back to the starting spot, still facing north
        for student in joining:
            student.set_pos(student.next_pos('S'))
        show_gym(axes, gym, students, title, activity.name, move, speed)


def run_combo(axes, gym, students, activity, title, speed):
    """Combo: jab, cross and round kick in a row, done twice and scored"""
    # The front line starts one row further back than in technique
    # practice, so the jab does not step into the Master
    joining = start_activity(axes, gym, students, activity, title, 3,
                             speed)
    for repeat in range(2):
        for move in ['Jab', 'Cross', 'Round kick', 'Reset']:
            for student in joining:
                if move == 'Jab':
                    # Step forward
                    student.step('N')
                elif move == 'Cross':
                    # Move one cell left, still facing north
                    student.set_pos(student.next_pos('W'))
                elif move == 'Round kick':
                    # Turn right
                    student.face('E')
                else:
                    # Reset: back to the line-up spot, facing the Master
                    student.set_pos(student.target)
                    student.face('N')

                if move != 'Reset':
                    rank = student.get_rank()
                    chance = gym.ranks.get_chance(rank)
                    student.attempt_move(chance)
            details = 'Round ' + str(repeat + 1) + ': ' + move
            show_gym(axes, gym, students, title, activity.name, details,
                     speed)


def run_sparring(axes, gym, students, activity, title, rounds,
                 round_points, speed):
    """Sparring: similar ranks pair up and slide back and forth, scored

    Partners stand with 1 empty cell between them and 2 between pairs.
    A student left without a partner queues at the side of the ring
    """
    name = activity.name
    zone = gym.get_zone(activity.zone_name)
    joining, resting = split_students(students, activity, gym.ranks)
    waiting_area = gym.get_zone('Waiting')
    spots = zone_spots(waiting_area, len(resting), 0, 4, 2)
    send_to_spots(resting, spots, 'Waiting')
    gym.master.set_target(master_spot(zone))

    # In rank order, each fighter is paired with the next one in the list
    fighters = sort_by_rank(joining, gym.ranks)
    lefts = []
    rights = []
    row = zone.row_min + 2
    col = zone.col_min + 3
    for i in range(0, len(fighters) - 1, 2):
        lefts.append(fighters[i])
        rights.append(fighters[i + 1])
        fighters[i].set_target((row, col))
        fighters[i + 1].set_target((row, col + 2))
        col += 5

        # Start a new row of pairs when this one is full
        if col + 3 > zone.col_max:
            col = zone.col_min + 3
            row += 2
    for student in fighters:
        student.set_state('Queueing')

    # With an odd number, the last fighter waits at the side of the ring
    if len(fighters) % 2 == 1:
        spare = fighters[len(fighters) - 1]
        spare.set_target((zone.row_min + 2, zone.col_max - 1))
    walk_to_targets(axes, gym, students, title, name, 'Pairing up', speed)

    # Partners face each other before the first round
    paired = lefts + rights
    for student in lefts:
        student.face('E')
    for student in rights:
        student.face('W')
    for student in paired:
        student.set_state('Active')

    for number in range(1, rounds + 1):
        details = 'Round ' + str(number) + ' of ' + str(rounds)

        # Each round the pairs slide together
        direction = 'W'
        if number % 2 == 0:
            direction = 'E'

        # Timestep 1: one partner steps forward as the other steps back
        for student in paired:
            student.set_pos(student.next_pos(direction))
        show_gym(axes, gym, students, title, name, details, speed)

        # Timestep 2: back to their spots, and each may score a point
        for student in paired:
            student.set_pos(student.target)
            chance = gym.ranks.get_chance(student.get_rank())
            student.spar_round(chance, round_points)
        show_gym(axes, gym, students, title, name, details, speed)


def passes_grading(student, ranks):
    """Returns True if the student has earned the next belt

    Accuracy must be at least the success chance of their belt + 0.10.
    Green and Blue belts must also score 75% of the sparring points
    they could have won. Black belts are at the top, so they never pass
    """
    rank = student.get_rank()
    passed = student.get_accuracy() >= ranks.get_chance(rank) + 0.10
    if ranks.is_at_least(rank, 'Green'):
        possible = student.points_max
        enough_points = student.sparring_points >= 0.75 * possible
        passed = passed and enough_points
    if rank == 'Black':
        passed = False
    return passed


def run_grading(axes, gym, students, activity, title, speed):
    """Grading: line up by rank, then the Master grades one at a time

    Each graded student leaves for the waiting area while the next
    one is graded
    """
    name = activity.name
    zone = gym.get_zone(activity.zone_name)
    ordered = sort_by_rank(students, gym.ranks)
    spots = zone_spots(zone, len(ordered), 3, 2, 3)
    send_to_spots(ordered, spots, 'Queueing')
    gym.master.set_target(master_spot(zone))
    walk_to_targets(axes, gym, students, title, name,
                    'Lining up for grading', speed)
    for student in students:
        student.face('N')

    waiting_area = gym.get_zone('Waiting')
    waiting_spots = zone_spots(waiting_area, len(ordered), 0, 4, 2)

    # The first students graded take the furthest spots
    waiting_spots.reverse()
    for i in range(len(ordered)):
        student = ordered[i]
        student.set_state('Active')
        if passes_grading(student, gym.ranks):
            student.promote(gym.ranks.next_rank(student.get_rank()))
            details = student.name + ': promoted to ' + student.get_rank()
        else:
            details = student.name + ': stays ' + student.get_rank()

        # One timestep each, while the students already graded walk off
        show_gym(axes, gym, students, title, name, details, speed)
        student.set_state('Waiting')
        student.set_target(waiting_spots[i])

    # Everyone has been graded, so the waiting students stand still
    gym.wandering = False

    # Grading ends when the last student graded reaches the waiting area
    if len(ordered) > 0:
        last = ordered[len(ordered) - 1]
        while not last.at_target():
            show_gym(axes, gym, students, title, name,
                     'Grading is finished', speed)


def run_end_of_class(axes, gym, students, title, timesteps, speed):
    """Shows the end of the class for a few timesteps"""
    for timestep in range(timesteps):
        show_gym(axes, gym, students, title, 'End of class',
                 'The class has finished', speed)


# ---------- #
# User input #
# ---------- #

def ask_class():
    """Asks which class to run until the user types 1, 2 or 3

    Returns the name of the file of students and the name of the class
    """
    filenames = ['students_mixed.csv', 'students_beginners.csv',
                 'students_advanced.csv']
    class_names = ['Mixed class', 'Beginners class', 'Advanced class']

    print('Which class?')
    for i in range(len(class_names)):
        print(' ', i + 1, '-', class_names[i])

    choice = 0
    while choice == 0:
        text = input('Class (1, 2 or 3): ')
        if text in ['1', '2', '3']:
            choice = int(text)
        else:
            print('Please type 1, 2 or 3')

    return filenames[choice - 1], class_names[choice - 1]


def ask_speed():
    """Asks for the display speed until the user types 1 or 2"""
    level = 0
    while level == 0:
        text = input('Display speed - 1 (normal) or 2 (fast): ')
        if text in ['1', '2']:
            level = int(text)
        else:
            print('Please type 1 or 2')
    return level


# ---- #
# Main #
# ---- #

def run_class(students, ranks, class_name, level):
    """Sets up the gym, runs one class and shows the summary

    level is the display speed chosen by the user: 1 or 2
    """
    rows = 20
    cols = 40
    briefing_steps = 3      # Timesteps the class briefing lasts
    end_steps = 3           # Timesteps the end of class is shown for
    jog_laps = 1            # Times round the loop in the warmup
    sparring_rounds = 4     # Rounds each pair spars for
    round_points = 25       # Points for scoring in one sparring round

    # Display speed: seconds each drawn timestep stays on screen, and
    # how many timesteps pass per drawing, for speed levels 1 and 2
    pauses = [0.05, 0.01]
    skips = [1, 3]
    speed = pauses[level - 1]

    zones = make_zones()
    floor = make_floor(zones, rows, cols)
    master = Master('Master Lucas', master_spot(zones[0]))
    gym = Gym(floor, zones, master, ranks)
    gym.skip = skips[level - 1]

    # Students start lined up on the main floor in rank order, lowest
    # belts nearest the Master
    ordered = sort_by_rank(students, ranks)
    spots = zone_spots(gym.get_zone('Main floor'), len(ordered), 3, 2, 3)
    place_at_spots(ordered, spots, 'N')
    activities = make_activities()

    # Two plots side by side: floor on the left, info panel on right
    fig, axes = plt.subplots(1, 2, figsize=(14, 6),
                             gridspec_kw={'width_ratios': [4, 1]})
    fig.suptitle('Kickboxing Gym', fontsize=15, fontweight='bold')

    # Draw once so the layout can be set before the animation starts
    plot_gym(axes, gym, students, class_name, 'Class briefing',
             'The Master explains the class')
    plt.tight_layout(rect=(0, 0, 1, 0.94))

    # Full screen window (press f to exit, q to close window)
    manager = plt.get_current_fig_manager()
    manager.full_screen_toggle()

    # Class briefing
    run_briefing(axes, gym, students, class_name + ' | Class briefing',
                 briefing_steps, speed)

    # Run all activities
    for activity in activities:
        title = class_name + ' | ' + activity.name
        joining, resting = split_students(students, activity, ranks)

        if len(joining) == 0:
            # Nobody has the rank for this activity, so it is left out
            print('No students can join', activity.name, '- skipped')

        elif activity.name == 'Warmup':
            run_warmup(axes, gym, students, activity, title, jog_laps, speed)

        elif activity.name == 'Technique practice':
            run_technique(axes, gym, students, activity, title, speed)

        elif activity.name == 'Combo':
            run_combo(axes, gym, students, activity, title, speed)

        elif activity.name == 'Sparring':
            run_sparring(axes, gym, students, activity, title,
                         sparring_rounds, round_points, speed)

        elif activity.name == 'Grading':
            run_grading(axes, gym, students, activity, title, speed)

    # End of class
    run_end_of_class(axes, gym, students, class_name + ' | End of class',
                     end_steps, speed)

    # Summary: a table, three graphs and the saved files
    show_summary(students, ranks, class_name,
                 sparring_rounds * round_points)

    plt.show()


def main():
    """Asks for the class and the speed, loads the students and runs it"""
    max_students = 30
    filename, class_name = ask_class()
    level = ask_speed()

    ranks = Ranks()
    students = load_students(filename, ranks, max_students)
    if len(students) == 0:
        print('No students were loaded, so there is no class to run')
    else:
        run_class(students, ranks, class_name, level)


if __name__ == '__main__':
    main()
