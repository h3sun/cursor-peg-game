#!/usr/bin/env python3
"""
Peg Solitaire Game - Triangular "Cracker-Barrel" Version

A complete implementation of the classic peg solitaire game with:
- Core game model with legal move validation
- DFS solver with backtracking
- Tkinter-based GUI with animation
- Command-line solve mode
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
import threading
import time
from typing import List, Tuple, Optional, Set
import sys


class PegBoard:
    """Core game model for Peg Solitaire."""
    
    # Board layout (15 holes in triangular pattern)
    # Index mapping:
    #     0
    #    1 2
    #   3 4 5
    #  6 7 8 9
    # 10 11 12 13 14
    
    # Pre-computed legal jump patterns: (from, over, to)
    LEGAL_JUMPS = [

        # ─── Starting from point 0 ───
        (0, 1, 3), (0, 2, 5),

        # ─── Starting from point 1 ───
        (1, 3, 6), (1, 4, 8),

        # ─── Starting from point 2 ───
        (2, 5, 9), (2, 4, 7),

        # ─── Starting from point 3 ───
        (3, 6, 10), (3, 4, 5), (3, 1, 0), (3, 7,12),

        # ─── Starting from point 4 ───
        (4, 7,11), (4, 8,13),

        # ─── Starting from point 5 ───
        (5, 9,14), (5, 4, 3), (5, 2, 0), (5, 8,12),

        # ─── Starting from point 6 ───
        (6, 3, 1), (6, 7, 8),

        # ─── Starting from point 7 ───
        (7, 4, 2), (7, 8, 9),

        # ─── Starting from point 8 ───
        (8, 4, 1), (8, 7, 6),

        # ─── Starting from point 9 ───
        (9, 5, 2), (9, 8, 7),

        # ─── Starting from point 10 ───
        (10, 6, 3), (10,11,12),

        # ─── Starting from point 11 ───
        (11, 7, 4), (11,12,13),

        # ─── Starting from point 12 ───
        (12, 7, 3), (12, 8, 5), (12,11,10), (12,13,14),

        # ─── Starting from point 13 ───
        (13, 8, 4), (13,12,11),

        # ─── Starting from point 14 ───
        (14, 9, 5), (14,13,12)
    ]
    
    def __init__(self, initial_empty: int = 0):
        """Initialize board with all pegs except one empty hole."""
        self.board = [1] * 15  # 1 = peg, 0 = empty
        self.board[initial_empty] = 0
        self.move_history = []
    
    def get_peg_count(self) -> int:
        """Return number of pegs remaining."""
        return sum(self.board)
    
    def is_valid_move(self, from_pos: int, over_pos: int, to_pos: int) -> bool:
        """Check if a move is valid."""
        return (0 <= from_pos < 15 and 0 <= over_pos < 15 and 0 <= to_pos < 15 and
                self.board[from_pos] == 1 and  # from has peg
                self.board[over_pos] == 1 and  # over has peg
                self.board[to_pos] == 0 and    # to is empty
                (from_pos, over_pos, to_pos) in self.LEGAL_JUMPS)
    
    def get_legal_moves(self) -> List[Tuple[int, int, int]]:
        """Get all legal moves from current board state."""
        moves = []
        for from_pos, over_pos, to_pos in self.LEGAL_JUMPS:
            if self.is_valid_move(from_pos, over_pos, to_pos):
                moves.append((from_pos, over_pos, to_pos))
        return moves
    
    def apply_move(self, from_pos: int, over_pos: int, to_pos: int) -> bool:
        """Apply a move to the board. Returns True if successful."""
        if not self.is_valid_move(from_pos, over_pos, to_pos):
            return False
        
        self.board[from_pos] = 0  # remove from
        self.board[over_pos] = 0  # remove jumped
        self.board[to_pos] = 1    # place to
        self.move_history.append((from_pos, over_pos, to_pos))
        return True
    
    def undo_move(self) -> bool:
        """Undo the last move. Returns True if successful."""
        if not self.move_history:
            return False
        
        from_pos, over_pos, to_pos = self.move_history.pop()
        self.board[from_pos] = 1  # restore from
        self.board[over_pos] = 1  # restore jumped
        self.board[to_pos] = 0    # remove from to
        return True
    
    def get_state_hash(self) -> int:
        """Get a hash of the current board state for memoization."""
        return sum(self.board[i] << i for i in range(15))
    
    def reset(self, empty_pos: int = 0):
        """Reset board to initial state."""
        self.board = [1] * 15
        self.board[empty_pos] = 0
        self.move_history.clear()


class PegSolver:
    """DFS solver for Peg Solitaire."""
    
    def __init__(self, board: PegBoard):
        self.board = board
        self.visited_states: Set[int] = set()
        self.best_solution: List[Tuple[int, int, int]] = []
        self.solution_found = False
    
    def solve(self) -> List[Tuple[int, int, int]]:
        """Find a solution using DFS with backtracking."""
        self.visited_states.clear()
        self.best_solution.clear()
        self.solution_found = False
        
        # Heuristic: prefer moves toward center
        center_positions = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
        center_positions.sort(key=lambda x: abs(x - 7))  # 7 is roughly center
        
        self._dfs_solve(center_positions)
        return self.best_solution.copy()
    
    def _dfs_solve(self, move_ordering: List[int]):
        """Recursive DFS solver with memoization."""
        if self.solution_found:
            return
        
        current_pegs = self.board.get_peg_count()
        if current_pegs == 1:
            # Found a solution!
            self.best_solution = self.board.move_history.copy()
            self.solution_found = True
            return
        
        if current_pegs == 0:
            return  # No pegs left, not a valid solution
        
        # Check if we've seen this state before
        state_hash = self.board.get_state_hash()
        if state_hash in self.visited_states:
            return
        
        self.visited_states.add(state_hash)
        
        # Get legal moves and sort by heuristic
        legal_moves = self.board.get_legal_moves()
        legal_moves.sort(key=lambda move: move_ordering.index(move[2]))  # Sort by destination
        
        for from_pos, over_pos, to_pos in legal_moves:
            self.board.apply_move(from_pos, over_pos, to_pos)
            self._dfs_solve(move_ordering)
            self.board.undo_move()
            
            if self.solution_found:
                return
        
        # Remove from visited states for backtracking
        self.visited_states.discard(state_hash)


class PegGameGUI:
    """Tkinter-based GUI for Peg Solitaire."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Peg Solitaire - Cracker Barrel")
        self.root.geometry("600x700")
        self.root.resizable(False, False)
        
        # Game state
        self.board = PegBoard()
        self.solver = PegSolver(self.board)
        self.selected_peg = None
        self.solving = False
        self.animation_speed = 1500  # milliseconds (1.5 seconds per move)
        
        # Step-by-step solving state
        self.solution_moves = []
        self.current_move_index = 0
        self.step_mode = False
        
        # Board coordinates for drawing (hard-coded for triangular layout)
        self.peg_coords = [
            (300, 50),   # 0 - apex
            (250, 120), (350, 120),  # 1, 2
            (200, 190), (300, 190), (400, 190),  # 3, 4, 5
            (150, 260), (250, 260), (350, 260), (450, 260),  # 6, 7, 8, 9
            (100, 330), (200, 330), (300, 330), (400, 330), (500, 330)  # 10-14
        ]
        
        self.setup_ui()
        self.draw_board()
    
    def setup_ui(self):
        """Setup the user interface."""
        # Main frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="Peg Solitaire", 
                              font=("Arial", 20, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Canvas for board
        self.canvas = tk.Canvas(main_frame, width=600, height=400, 
                               bg="white", relief=tk.RAISED, bd=2)
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # Control buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Reset", command=self.reset_game,
                 width=10, height=2).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Solve", command=self.solve_game,
                 width=10, height=2).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Choose Start", command=self.choose_start,
                 width=10, height=2).pack(side=tk.LEFT, padx=5)
        
        # Step-by-step solving button
        self.next_move_button = tk.Button(button_frame, text="Next Move", 
                                         command=self.next_move, state=tk.DISABLED,
                                         width=10, height=2)
        self.next_move_button.pack(side=tk.LEFT, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Pegs: 14 | Click a peg to select it")
        status_label = tk.Label(main_frame, textvariable=self.status_var,
                               font=("Arial", 12), relief=tk.SUNKEN, bd=1)
        status_label.pack(fill=tk.X, pady=10)
        
        # Move history
        history_frame = tk.Frame(main_frame)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(history_frame, text="Move History:", 
                font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        self.history_text = tk.Text(history_frame, height=8, width=50,
                                   font=("Courier", 10))
        scrollbar = tk.Scrollbar(history_frame, orient=tk.VERTICAL, 
                                command=self.history_text.yview)
        self.history_text.configure(yscrollcommand=scrollbar.set)
        
        self.history_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def draw_board(self):
        """Draw the current board state."""
        self.canvas.delete("all")
        
        # Draw holes
        for i, (x, y) in enumerate(self.peg_coords):
            color = "lightgray" if self.board.board[i] == 0 else "brown"
            self.canvas.create_oval(x-15, y-15, x+15, y+15, 
                                   fill=color, outline="black", width=2,
                                   tags=f"hole_{i}")
            
            # Draw peg numbers for debugging
            self.canvas.create_text(x, y, text=str(i), font=("Arial", 8))
        
        # Highlight selected peg
        if self.selected_peg is not None:
            x, y = self.peg_coords[self.selected_peg]
            self.canvas.create_oval(x-20, y-20, x+20, y+20, 
                                   outline="red", width=3, tags="selection")
        
        # Update status
        self.status_var.set(f"Pegs: {self.board.get_peg_count()} | "
                           f"Moves: {len(self.board.move_history)}")
        
        # Update history
        self.update_history()
    
    def on_canvas_click(self, event):
        """Handle canvas clicks for peg selection and moves."""
        if self.solving or self.step_mode:
            return
        
        # Find which hole was clicked
        clicked_hole = None
        for i, (x, y) in enumerate(self.peg_coords):
            if ((x - 15) <= event.x <= (x + 15) and 
                (y - 15) <= event.y <= (y + 15)):
                clicked_hole = i
                break
        
        if clicked_hole is None:
            return
        
        if self.selected_peg is None:
            # First click - select a peg
            if self.board.board[clicked_hole] == 1:  # Has peg
                self.selected_peg = clicked_hole
                self.draw_board()
        else:
            # Second click - try to make a move
            if self.selected_peg == clicked_hole:
                # Clicked same peg - deselect
                self.selected_peg = None
                self.draw_board()
            else:
                # Try to find a valid move
                legal_moves = self.board.get_legal_moves()
                for from_pos, over_pos, to_pos in legal_moves:
                    if from_pos == self.selected_peg and to_pos == clicked_hole:
                        # Valid move found
                        self.board.apply_move(from_pos, over_pos, to_pos)
                        self.selected_peg = None
                        self.draw_board()
                        
                        # Check for win condition
                        if self.board.get_peg_count() == 1:
                            messagebox.showinfo("Congratulations!", 
                                              "You won! Only one peg remains.")
                        elif self.board.get_peg_count() == 0:
                            messagebox.showinfo("Game Over", 
                                              "No pegs remaining!")
                        elif not self.board.get_legal_moves():
                            messagebox.showinfo("Game Over", 
                                              "No more moves possible!")
                        return
                
                # Invalid move
                messagebox.showwarning("Invalid Move", 
                                     "That's not a valid move!")
    
    def reset_game(self):
        """Reset the game to initial state."""
        self.board.reset()
        self.selected_peg = None
        self.solving = False
        self.step_mode = False
        self.solution_moves = []
        self.current_move_index = 0
        self.next_move_button.config(state=tk.DISABLED)
        self.draw_board()
    
    def choose_start(self):
        """Let user choose starting empty position."""
        if self.board.move_history:
            if not messagebox.askyesno("Reset Required", 
                                     "Changing start position will reset the game. Continue?"):
                return
        
        try:
            empty_pos = simpledialog.askinteger("Choose Start Position", 
                                              "Enter empty hole position (0-14):",
                                              minvalue=0, maxvalue=14)
            if empty_pos is not None:
                self.board.reset(empty_pos)
                self.selected_peg = None
                self.solving = False
                self.step_mode = False
                self.solution_moves = []
                self.current_move_index = 0
                self.next_move_button.config(state=tk.DISABLED)
                self.draw_board()
        except:
            pass
    
    def solve_game(self):
        """Solve the game in a background thread."""
        if self.solving:
            return
        
        self.solving = True
        self.status_var.set("Solving... Please wait.")
        
        def solve_thread():
            solution = self.solver.solve()
            
            if solution:
                self.root.after(0, lambda: self.start_step_mode(solution))
            else:
                self.root.after(0, lambda: self.show_no_solution())
        
        threading.Thread(target=solve_thread, daemon=True).start()
    
    def start_step_mode(self, solution: List[Tuple[int, int, int]]):
        """Start step-by-step solving mode."""
        self.solving = False
        self.reset_game()
        
        if not solution:
            self.show_no_solution()
            return
        
        self.solution_moves = solution
        self.current_move_index = 0
        self.step_mode = True
        
        # Enable the Next Move button
        self.next_move_button.config(state=tk.NORMAL)
        
        self.status_var.set(f"Step mode: Click 'Next Move' to advance. Move 1 of {len(solution)}")
    
    def next_move(self):
        """Execute the next move in step mode."""
        if not self.step_mode or self.current_move_index >= len(self.solution_moves):
            return
        
        # Apply the current move
        from_pos, over_pos, to_pos = self.solution_moves[self.current_move_index]
        self.board.apply_move(from_pos, over_pos, to_pos)
        self.draw_board()
        
        self.current_move_index += 1
        
        # Update status
        if self.current_move_index >= len(self.solution_moves):
            self.status_var.set("Solution complete!")
            self.next_move_button.config(state=tk.DISABLED)
            self.step_mode = False
        else:
            self.status_var.set(f"Step mode: Click 'Next Move' to advance. Move {self.current_move_index + 1} of {len(self.solution_moves)}")
    
    def animate_solution(self, solution: List[Tuple[int, int, int]]):
        """Animate the solution moves (auto-play)."""
        self.solving = False
        self.reset_game()
        
        if not solution:
            self.show_no_solution()
            return
        
        self.status_var.set("Animating solution...")
        
        def animate_move(move_index):
            if move_index >= len(solution):
                self.status_var.set("Solution complete!")
                return
            
            from_pos, over_pos, to_pos = solution[move_index]
            self.board.apply_move(from_pos, over_pos, to_pos)
            self.draw_board()
            
            # Schedule next move
            self.root.after(self.animation_speed, lambda: animate_move(move_index + 1))
        
        animate_move(0)
    
    def show_no_solution(self):
        """Show message when no solution is found."""
        self.solving = False
        self.status_var.set("No solution found!")
        messagebox.showinfo("No Solution", 
                          "No solution exists for this starting position.")
    
    def update_history(self):
        """Update the move history display."""
        self.history_text.delete(1.0, tk.END)
        
        if not self.board.move_history:
            self.history_text.insert(tk.END, "No moves yet.\n")
            return
        
        for i, (from_pos, over_pos, to_pos) in enumerate(self.board.move_history, 1):
            self.history_text.insert(tk.END, 
                                   f"{i:2d}. {from_pos} → {to_pos} (over {over_pos})\n")
        
        self.history_text.see(tk.END)
    
    def run(self):
        """Start the GUI."""
        self.root.mainloop()


def solve_from_command_line(empty_pos: int = 0) -> List[Tuple[int, int, int]]:
    """Solve the game from command line and return solution."""
    board = PegBoard(empty_pos)
    solver = PegSolver(board)
    solution = solver.solve()
    
    if solution:
        print(f"Solution found! {len(solution)} moves to win.")
        print("Moves:")
        for i, (from_pos, over_pos, to_pos) in enumerate(solution, 1):
            print(f"{i:2d}. {from_pos} → {to_pos} (over {over_pos})")
    else:
        print("No solution found for this starting position.")
    
    return solution


def main():
    """Main entry point."""
    if len(sys.argv) > 1 and sys.argv[1] == "--solve":
        # Command line solve mode
        empty_pos = 0
        if len(sys.argv) > 2:
            try:
                empty_pos = int(sys.argv[2])
                if not (0 <= empty_pos <= 14):
                    raise ValueError
            except ValueError:
                print("Error: Empty position must be 0-14")
                return
        
        solve_from_command_line(empty_pos)
    else:
        # GUI mode
        game = PegGameGUI()
        game.run()


if __name__ == "__main__":
    main()
