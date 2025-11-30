import json
import random
import os
import dotenv
import google.generativeai as genai

dotenv.load_dotenv()

try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    print("Error: GEMINI_API_KEY environment variable not set.")
    print("Please set your API key to run this function.")

def load_dict(filename):
    with open(filename, "r") as f:
        return json.load(f)
        
class AI:
    """Tic-Tac-Toe AI supporting unbeatable and friendly modes."""

    # Class-level shared data
    ai_first: dict = load_dict("tictactoe/utils/ai_first.json")
    player_first: dict = load_dict("tictactoe/utils/player_first.json")
    model = None  # Will hold the Gemini model after initialization

    def __init__(self, marker: str):
        if marker not in ("X", "O"):
            raise ValueError("marker must be 'X' or 'O'")
        self.marker = marker
        self.board = [""] * 9
        self.past_moves = []

    # ---------- Class Methods ----------
    @classmethod
    def initialize_model(cls, model_name: str = "gemini-2.5-flash-lite"):
        """
        Initialize and store the Gemini model as a class variable.
        Should be called once before using friendly_move.
        """
        try:
            cls.model = genai.GenerativeModel(model_name)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Gemini model: {e}")

    # ---------- Internal Helpers ----------
    def _call_gemini_api(self, prompt: str) -> str:
        """Call the Gemini API and return its response text."""
        if self.model is None:
            raise RuntimeError(
                "Gemini model not initialized. Call AI.initialize_model() first."
            )
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"An error occurred with the Gemini API: {e}")
            return ""

    # ---------- AI Behaviors ----------
    def unbeatable_move(self, board: list) -> int | None:
        """
        Use precomputed dictionaries to select the unbeatable move.
        Returns the flat index (0–8) or None if no move found.
        """
        store = self.ai_first if self.marker == "X" else self.player_first
        self.board = board.copy()

        if self.marker == "X":
            # Track the first X move for history
            if "X" in board:
                x_index = board.index("X")
                self.past_moves.append((x_index // 3, x_index % 3))

        key = str(board)
        if key not in store:
            return None

        i, j = store[key]
        self.past_moves.append((i, j))
        board[i * 3 + j] = self.marker
        self.board = board.copy()
        return i * 3 + j

    def friendly_move(self, board: list) -> int | None:
        """
        Use the Gemini API to select a casual, human-like move.
        Returns the chosen move as a flat index (0–8).
        """
        self.board = board.copy()
        valid_moves = [i for i, spot in enumerate(board) if spot == ""]
        if not valid_moves:
            return None

        prompt = (
            f"###ROLE###\n"
            f"Adopt the persona of a casual Tic-Tac-Toe player. You enjoy the game and aim to win, "
            f"but play naturally like a human. Always block immediate winning moves by the opponent, "
            f"and try to create winning opportunities for yourself. You may occasionally make a subtle mistake, "
            f"such as missing a non-critical fork, but do not intentionally let the opponent win.\n\n"
        
            f"###TASK###\n"
            f"Analyze the current board and choose your move from the available indices. "
            f"Occasionally make a small, human-like error, but avoid obvious blunders. "
            f"Balance winning strategy with a casual, natural playstyle.\n\n"
        
            f"Board state: {board}\n"
            f"Your marker: '{self.marker}'\n"
            f"Available moves: {valid_moves}\n"
            f"Your past moves: {self.past_moves}\n\n"
        
            f"###CONSTRAINTS###\n"
            f"- Always respond with a single number representing the chosen board index.\n"
            f"- Never output anything other than the number: no text, labels, quotes, or explanations.\n"
            f"- Only pick from the available moves.\n"
            f"- Occasionally miss non-critical opportunities (e.g., a fork) to simulate human-like errors.\n"
            f"- Never intentionally let the opponent win.\n"
            f"- Make sure the move feels natural and casual, like a relaxed human player.\n\n"
        
            f"###EXAMPLE###\n"
            f"Input:\n"
            f"board_state: ['X', '', '']\n"
            f"Your marker: 'O'\n"
            f"Available moves: [1, 2, 3, 4, 5, 6, 7, 8]\n"
            f"Past moves: []\n"
            f"Reasoning: The opponent has a potential fork opportunity at positions 4 and 6, "
            f"but it's subtle and not immediately winning. As a casual player, you may miss this.\n"
            f"Chosen move: 1\n\n"
        
            f"###OUTPUT FORMAT###\n"
            f"- Respond with a single integer representing the board index you choose.\n"
            f"- Do not include quotes, punctuation, or additional text.\n"
            f"- The integer must be one of the available moves.\n"
            f"- Example: 4"
        )

        api_response = self._call_gemini_api(prompt)

        try:
            chosen_move = int(api_response)
            if chosen_move in valid_moves:
                self.past_moves.append(chosen_move)
                self.board[chosen_move] = self.marker
                return chosen_move
            else:
                print(f"Warning: Gemini suggested invalid move ({chosen_move}).")
        except (ValueError, TypeError):
            print(f"Warning: Could not parse Gemini response ('{api_response}').")

        # Fallback: pick a random valid move
        print(f"Falling back to random move.")
        chosen_move = random.choice(valid_moves)
        self.past_moves.append(chosen_move)
        self.board[chosen_move] = self.marker
        return chosen_move

        
if __name__ == "__main__":
    import time
    model = genai.GenerativeModel('gemini-2.5-flash')

    start = time.perf_counter()
    print(model.generate_content("Say 'ping'.").text)
    print(f"Latency: {time.perf_counter() - start:.2f} s")
    # Measure model initialization time
    start = time.perf_counter()
    AI.initialize_model()
    end = time.perf_counter()
    print(f"Model initialized in {end - start:.4f} seconds.")

    ai = AI("X")

    board = ["X", "", "",
             "", "O", "",
             "", "", ""]

    while True:
        # --- Measure AI move time ---
        start = time.perf_counter()
        move = ai.friendly_move(board)
        end = time.perf_counter()
        print(f"AI move generation took {end - start:.4f} seconds.")

        if move is None:
            print("No move found, game over or invalid state.")
            break

        print(f"AI ({ai.marker}) plays at index {move}")
        board[move] = ai.marker

        # --- Measure Nexus taunt generation time ---
        start = time.perf_counter()
        comment = AI.get_nexus_comment(
            board_state=board,
            ai_marker=ai.marker,
            human_marker="X" if ai.marker == "O" else "O",
            ai_move=move
        )
        end = time.perf_counter()
        print(f"Nexus taunt generation took {end - start:.4f} seconds.")
        print(comment)

        print("\nCurrent board:")
        for i in range(3):
            print(board[i * 3:(i + 1) * 3])

        # Check for game end
        if all(cell != "" for cell in board):
            print("Board full, game over.")
            break

        # --- Measure player input (for clarity, not necessary for timing AI) ---
        player_move = int(input("Enter your move (0-8): "))
        if board[player_move] != "":
            print("Invalid move, cell already taken.")
            continue

        board[player_move] = "O" if ai.marker == "X" else "X"