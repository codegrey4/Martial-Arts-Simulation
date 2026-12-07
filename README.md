# Martial Arts Simulation

A Python simulation of a kickboxing class. A Master and a class of students with different belt ranks move around a gym floor through a briefing, warmup, technique practice, combo, sparring and grading. The class is animated with Matplotlib, and at the end the program prints a results table and draws summary graphs.

## Screenshots

### Class briefing

<table>
  <tr>
    <td><img width="800" alt="Class briefing" src="https://github.com/user-attachments/assets/6ef3554f-485b-475e-831e-ebfb64ee1119" /></td>
  </tr>
</table>

---

### Sparring

<table>
  <tr>
    <td><img width="800" alt="Sparring" src="https://github.com/user-attachments/assets/347324d2-9949-45df-b08d-27b2c1780d7c" /></td>
  </tr>
</table>

---

### Summary graphs (mixed class)

<table>
  <tr>
    <td><img width="100%" alt="Accuracy" src="Summary%20Graphs/summary_mixed_class_accuracy.png" /></td>
    <td><img width="100%" alt="Sparring points" src="Summary%20Graphs/summary_mixed_class_sparring.png" /></td>
    <td><img width="100%" alt="Promotions" src="Summary%20Graphs/summary_mixed_class_promotions.png" /></td>
  </tr>
</table>

## Built With

- Python 3
- Matplotlib (animation and graphs)
- NumPy (gym floor colours)
- pandas (results table)

## Features

- Five belt ranks (White, Yellow, Green, Blue, Black). Each rank has a success chance for performing a move, from 0.60 for White to 0.90 for Black.
- A 20 by 40 gym floor with four zones: main floor, technique area, sparring ring and waiting area.
- Students drawn as circles: the fill is the belt colour, the outline shows their state (Waiting, Queueing or Active) and the arrow shows the way they face. The Master is a star.
- An info panel with the current activity, the number of students in each state, and legends.
- A class made of these parts, in order:
  - Briefing
  - Warmup: jogging, lining up by rank, boxer's bounce, leg swings and sumo squats
  - Technique practice: jab, cross, side kick and round kick
  - Combo (Yellow belt and above)
  - Sparring (Green belt and above): students are paired by rank and spar for four rounds
  - Grading
- Activities are skipped if nobody has the rank to join, for example sparring in the beginners class.
- Grading rule: a student is promoted if their accuracy is at least their rank's success chance plus 0.10. Green and Blue belts also need at least 75% of their possible sparring points. Black belts are never promoted, and a student goes up one rank at most.
- Three class files to choose from: mixed, beginners and advanced.
- Two display speeds: normal and fast.
- A summary at the end of each class:
  - A results table printed in the console and saved as a CSV file
  - Three bar graphs saved as PNG files: average accuracy by rank, average sparring points by rank, and students and promotions by rank
- Results are random, so every run gives different scores and promotions.

## How to Run

1. Install the libraries:

   ```
   pip install numpy matplotlib pandas
   ```

2. Keep `pySim.py`, `pySummary.py`, `pykwondo.py` and the three `students_*.csv` files in the same folder.

3. Run the program, using either of these:

   - **Spyder:** open `pySim.py` and press Run (F5). The animation needs its own window, so if the plot appears inside the console, go to Tools > Preferences > IPython console > Graphics and set the backend to Automatic.
   - **Command line:** in the project folder, run:

     ```
     python pySim.py
     ```

4. Follow the prompts:

   - Class: type `1` for the mixed class, `2` for beginners or `3` for advanced.
   - Display speed: type `1` for normal or `2` for fast.

5. The animation opens in a full screen window. Press `f` to leave full screen and `q` to close the window.

When the class ends, the results table is printed, and the results CSV and the three graphs are saved in the folder you ran the program from. The `Result files` and `Summary graphs` folders in this repository hold example output from earlier runs.
