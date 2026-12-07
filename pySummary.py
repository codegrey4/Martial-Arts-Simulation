#
# pySummary.py - summary of the kickboxing class: 
#                table, graphs and files
#

import pandas as pd
import matplotlib.pyplot as plt


# ------- #
# Numbers #
# ------- #

def rank_summary(students, ranks):
    """Returns four lists holding the results of the class for each belt

    The lists are the number of students, their average accuracy,
    their average sparring points and the number promoted. Each list
    has one value per belt, lowest belt first. Students are counted
    under the belt they started the class with
    """

    counts = []
    accuracies = []
    points = []
    promotions = []

    for name in ranks.names:
        count = 0
        accuracy_total = 0.0
        points_total = 0
        promoted = 0

        for student in students:
            if student.start_rank == name:
                count += 1
                accuracy_total += student.get_accuracy()
                points_total += student.sparring_points

                if student.promoted:
                    promoted += 1

        counts.append(count)
        promotions.append(promoted)

        # A belt with no students has averages of 0, cannot divide by zero
        if count > 0:
            accuracies.append(accuracy_total / count)
            points.append(points_total / count)

        else:
            accuracies.append(0.0)
            points.append(0.0)

    return counts, accuracies, points, promotions


# ----- #
# Table #
# ----- #

def make_table(students, ranks, max_points):
    """Returns a table (DataFrame) with one row per student, in rank order"""
    names = []
    belts = []
    accuracies = []
    points = []
    promoted = []

    for name in ranks.names:
        for student in students:
            if student.start_rank == name:
                names.append(student.name)
                belts.append(name)
                accuracies.append(round(student.get_accuracy() * 100))

                # Students who did not spar have no score to show
                if student.sparring_rounds > 0:
                    points.append(student.sparring_points)
                else:
                    points.append('N/A')

                if student.promoted:
                    promoted.append('Yes')
                else:
                    promoted.append('No')

    table = pd.DataFrame({'Name': names,
                          'Rank': belts,
                          'Accuracy (%)': accuracies,
                          'Sparring points (/' + str(max_points) + ')': points,
                          'Promoted': promoted})

    # Number the rows from 1 instead of 0
    table.index = range(1, len(table) + 1)

    return table


def print_table(table):
    """Prints the table"""
    print()
    print(table.to_string())


# ------ #
# Graphs #
# ------ #

# Graph 1 - Average accuracy
def plot_accuracy(accuracies, ranks, class_name):
    """Draws a bar graph of the average accuracy of each rank

    The red line shows the success chance of each rank, to compare.
    Returns the figure so it can be saved
    """
    fig, ax = plt.subplots(figsize=(7, 5))

    ax.bar(ranks.names, accuracies, color=ranks.colours, edgecolor='black')

    ax.plot(ranks.names, ranks.chances, color='red', marker='o',
            label='Success chance of ranks')

    ax.set_ylim(0, 1.05)
    ax.set_xlabel('Rank of student')
    ax.set_ylabel('Average accuracy')
    ax.set_title(class_name + ': average accuracy by rank')
    ax.legend(loc='upper left')

    return fig


# Graph 2 - Average sparring points
def plot_sparring(points, ranks, class_name, max_points):
    """Draws a bar graph of the average sparring points of each rank

    max_points is the most points a student could score.
    Returns the figure so it can be saved
    """
    fig, ax = plt.subplots(figsize=(7, 5))

    ax.bar(ranks.names, points, color=ranks.colours, edgecolor='black')

    # The dashed line marks the most points a student could score
    ax.axhline(max_points, color='grey', linestyle='--',
               label='Most points possible (' + str(max_points) + ')')

    ax.set_ylim(0, max_points * 1.25)
    ax.set_xlabel('Rank of student')
    ax.set_ylabel('Average sparring points')
    ax.set_title(class_name + ': average sparring points by rank')
    ax.legend(loc='upper left')

    return fig


# Graph 3 - Promotions per rank
def plot_promotions(counts, promotions, ranks, class_name):
    """Draws a bar graph of the students and promotions in each rank

    The wide bar is the number of students who started on the rank
    and the narrow striped bar is how many of them were promoted.
    Returns the figure so it can be saved
    """
    fig, ax = plt.subplots(figsize=(7, 5))

    ax.bar(ranks.names, counts, color=ranks.colours, edgecolor='black')

    # The striped bars in front show how many students were promoted
    ax.bar(ranks.names, promotions, width=0.4, color='lightgrey',
           edgecolor='black', hatch='//', label='Promoted to the next rank')

    ax.set_ylim(0, max(counts) + 2)
    ax.set_xlabel('Rank of student')
    ax.set_ylabel('Number of students')
    ax.set_title(class_name + ': students and promotions by rank')
    ax.legend(loc='upper right')

    return fig


# ----- #
# Files #
# ----- #

def save_figure(fig, graph_name, class_name):
    """Saves a figure as a PNG"""
    filename = 'summary_' + class_name + '_' + graph_name + '.png'
    # File names are easier to use in lower case with no spaces
    filename = filename.replace(' ', '_').lower()

    fig.savefig(filename)
    print('Saved', filename)


def save_table(table, class_name):
    """Saves the results table as a CSV file"""
    filename = 'results_' + class_name + '.csv'
    filename = filename.replace(' ', '_').lower()

    table.to_csv(filename, index=False)
    print('Saved', filename)


# ------- #
# Summary #
# ------- #

def show_summary(students, ranks, class_name, max_points):
    """Prints the table, draws the three graphs and saves all of them"""
    table = make_table(students, ranks, max_points)
    print_table(table)
    save_table(table, class_name)

    counts, accuracies, points, promotions = rank_summary(students, ranks)

    fig = plot_accuracy(accuracies, ranks, class_name)
    save_figure(fig, 'accuracy', class_name)

    fig = plot_sparring(points, ranks, class_name, max_points)
    save_figure(fig, 'sparring', class_name)

    fig = plot_promotions(counts, promotions, ranks, class_name)
    save_figure(fig, 'promotions', class_name)
