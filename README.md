# Peg Solitaire - Cracker Barrel Version

A complete implementation of the classic triangular Peg Solitaire game (also known as the "Cracker Barrel" version) with both GUI and command-line interfaces.

## Game Rules

- **Board**: 15 holes arranged in an equilateral triangle (rows of 1-2-3-4-5)
- **Start**: All holes filled with pegs except one empty hole (traditionally the apex)
- **Move**: Jump one adjacent peg into an empty hole immediately beyond it, orthogonally along row/column/diagonal within the triangular lattice (like checkers)
- **Goal**: Finish with exactly one peg on the board (ideally in the center)

## Features

### Core Game Model
- `PegBoard` class with efficient state management using a 15-element list
- Pre-computed legal jump patterns for fast move validation
- Move history tracking with undo capability
- State hashing for solver memoization

### Intelligent Solver
- Depth-first search (DFS) with backtracking
- State memoization to avoid revisiting positions
- Heuristic move ordering (prefers center-ward jumps)
- Finds optimal solutions efficiently

### Modern GUI
- Tkinter-based interface with clean, intuitive design
- Visual board representation with numbered holes
- Click-to-select and click-to-move interaction
- Real-time move validation and feedback
- Animated solution playback
- Move history display
- Status bar showing peg count and move count

### Additional Features
- Choose starting empty position
- Reset game functionality
- Background solving (keeps UI responsive)
- Command-line solve mode
- Win/lose condition detection

## Installation & Usage

### Requirements
- Python 3.6 or higher
- tkinter (usually bundled with Python)

### Running the Game

#### GUI Mode (Default)
```bash
python peg_solitaire.py
```

#### Command-Line Solve Mode
```bash
# Solve with default starting position (apex empty)
python peg_solitaire.py --solve

# Solve with custom starting empty position (0-14)
python peg_solitaire.py --solve 4
```

### How to Play

1. **Start the game**: Run the script to open the GUI
2. **Select a peg**: Click on any peg (brown circle) to select it
3. **Make a move**: Click on an empty hole (gray circle) to jump the selected peg
4. **Valid moves**: The game only allows legal jumps that follow the rules
5. **Goal**: Try to end with exactly one peg remaining

### GUI Controls

- **Reset**: Start a new game with the same starting position
- **Solve**: Automatically find and animate a solution
- **Choose Start**: Select a different starting empty position
- **Move History**: View all moves made in the current game

### Board Layout

The holes are numbered 0-14 in this pattern:
```
     0
    1 2
   3 4 5
  6 7 8 9
 10 11 12 13 14
```

## Technical Details

### Architecture
- **Model-View-Controller**: Clean separation between game logic and UI
- **Threading**: Background solving to keep UI responsive
- **Memoization**: Efficient state tracking for solver optimization
- **Animation**: Smooth move animation using tkinter's `after()` method

### Performance
- Fast move validation using pre-computed jump patterns
- Efficient state hashing for solver memoization
- Optimized DFS with heuristic move ordering
- Responsive UI with background processing

### Extensibility
- Easy to modify board layout or rules
- Solver can be extended with additional heuristics
- GUI can be enhanced with themes or additional features
- Command-line interface for automation

## Example Solutions

The solver can find solutions for various starting positions. For the traditional starting position (apex empty), a typical solution involves 13 moves and ends with one peg in the center.

## License

This implementation is provided as educational software. Feel free to modify and extend it for your own projects.

## Contributing

Feel free to submit improvements, bug fixes, or additional features!
