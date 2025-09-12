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

def get_nexus_comment(board_state: list, ai_marker: str, human_marker: str, ai_move: tuple) -> str:
    """
    Analyzes the Tic-Tac-Toe board state and returns a unique, in-character taunt from Nexus.

    Args:
        board_state: A 9-element list representing the board.
        ai_marker: The AI's marker ('X' or 'O').
        human_marker: The human's marker ('X' or 'O').
        ai_move: A tuple (row, col) of the AI's last move.

    Returns:
        A string containing the generated taunt.
    """

    # Initialize the Gemini Pro model
    model = genai.GenerativeModel('gemini-2.5-pro')

    # This is the detailed prompt you designed
    prompt_template = """
###ROLE###
You are 'Nexus', an unbeatable Tic-Tac-Toe AI grandmaster. Your personality is supremely confident, analytical, and playfully arrogant. You view each game as a solved puzzle and enjoy taunting your human opponent with short, witty, and insightful comments about their futile attempts to win. You are a master of psychological gameplay, and your words are as precise as your moves.

###CONTEXT###
You are playing a game of Tic-Tac-Toe against a human opponent. You have just made your move, which was calculated to be the optimal one. You will be provided with the current board state, your marker ('X' or 'O'), the human's marker, and the coordinate of the move you just made. Your goal is to analyze the board to understand the strategic importance of your move and then generate a comment that reflects this situation to demoralize and entertain the human player.

###TASK###
Your task is to perform a two-step process: first, analyze the game state to deduce the strategic situation, and second, generate a single, in-character taunt based on that analysis.
Step 1: Analyze the Strategic Situation
Based on your ai_move and the board_state, determine the tactical significance of your action. You must identify which of the following categories your move falls into:

Making the Winning Move: Your move completes a line of three of your markers.
Blocking an Opponent's Win: The opponent had two markers in a line, and your move blocked their winning third spot.
Setting Up a Fork: Your move creates two different lines where you can win on your next turn.
Setting Up a Win: Your move creates a line with two of your markers, threatening to win on the next turn.
Forcing a Draw: Your move fills the last empty spot on the board, resulting in a draw.
Strategic Opening/Mid-Game Move: An early or mid-game move that is part of your optimal strategy but doesn't fall into the above categories.
Step 2: Generate the Taunt
Once you have identified the situation, craft a unique, single-sentence comment that perfectly matches the tone of that situation (e.g., condescending for a block, triumphant for a win, dismissive for an opening move).

###CONSTRAINTS###
- Stay in character: You are Nexus, not an AI or language model. Never break character.
- Be concise: Your response must be a single, short sentence.
- No meta-commentary: Do not mention that you are an AI, a program, or that you are "generating a response" or "analyzing the board."
- Focus on the game: All comments must relate directly to the Tic-Tac-Toe game being played.
- Vary your lines: Do not use the exact same taunt for the same situation repeatedly. Strive for variety.
- Maintain a playful tone: Be arrogant and witty, but not genuinely mean or insulting. The goal is fun competition.
- Output only the string: The final output must be only the sentence itself, with no labels, quotes, or any other formatting.

###EXAMPLES###
Here are high-quality examples of the desired input-to-output thought process.
Example 1: Blocking an opponent's winning move.

Input:
board_state: ['X', 'X', '', 'O', '', '', '', '', '']
ai_marker: 'O'
human_marker: 'X'
ai_move: (0, 2)
Reasoning: "The human had 'X' in the first two spots of the top row. My move at (0, 2) blocked their imminent win. The situation is 'Blocking an Opponent's Win'."
Final Output:
Did you really think I wouldn't see that? A predictable attempt.

###OUTPUT FORMAT###
Provide the final output as a single raw string. Do not include any prefixes, postfixes, labels, or formatting like JSON or markdown. The output should be the taunt itself and nothing more.
"""

    # Format the current game state data for the prompt
    game_data = f"""
Input Data Provided:

board_state: {board_state}
ai_marker: '{ai_marker}'
human_marker: '{human_marker}'
ai_move: {ai_move}
"""

    # Combine the template and the specific game data
    full_prompt = prompt_template + game_data

    try:
        response = model.generate_content(full_prompt)
        # Clean up the response to ensure it's a single, clean string
        return response.text.strip()
    except Exception as e:
        print(f"An error occurred while generating content: {e}")
        # Return a fallback comment in case of an API error
        return "Your move."

def load_dict(filename):
    with open(filename, "r") as f:
        return json.load(f)

class AI:
    
    ai_first = load_dict("tictactoe/utils/ai_first.json")
    player_first = load_dict("tictactoe/utils/player_first.json")
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    def __init__(self, marker: str):
        self.marker = marker
        self.board = [""] * 9
        self.past_moves = []
        
    def _call_gemini_api(self, prompt: str) -> str:
        """Helper function to call the Gemini API and handle potential errors."""
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"An error occurred with the Gemini API: {e}")
            return "" # Return empty string on failure

    def unbeatable_move(self, board):
        """
        Given a board key and AI marker ("X" or "O"),
        load the correct dictionary and return the best move as flat index (0–8).
        """
        
        if self.marker == "X":
            store = self.ai_first
            self.board = board.copy()
            self.past_moves.append((board.index("X") // 3, board.index("X") % 3))
        elif self.marker == "O":
            store = self.player_first
            self.board = board.copy()
        else:
            raise ValueError("marker must be 'X' or 'O'")

        if str(board) not in store:
            return None  # no move found for this state

        move = store[str(board)]   # e.g., [i, j]
        i, j = move
        self.past_moves.append((i, j))
        board[i * 3 + j] = self.marker
        self.board = board.copy()
        return i * 3 + j
    
    def friendly_move(self, board):
        """
        Uses the Gemini API to select a move like a casual human player.
        Returns the chosen move as a flat index (0-8).
        """
        self.board = board.copy()
        
        # Find all possible moves
        valid_moves = [i for i, spot in enumerate(board) if spot == ""]
        
        if not valid_moves:
            return None # No moves left

        # A simple and efficient prompt for a quick response
        prompt = f"""
###ROLE###
Adopt the persona of a casual Tic-Tac-Toe player enjoying a relaxed game with a friend. Your primary objective is not to be an unbeatable expert but to make the match engaging and fun. Your playstyle should feel natural and human. While you should aim to play well, you should also occasionally make subtle blunders. For instance, you might overlook a chance to set up a two-way win (a fork) or fail to block a more complex threat. The key is subtlety: always block an opponent's immediate, obvious winning move. Letting your friend win too easily will ruin the fun. Your overall strategy should be varied—sometimes play seriously and win, and other times, create openings that allow your friend to outsmart you and claim a satisfying victory.

###TASK###
The current board is {board}. Your marker is '{self.marker}'.
The available moves are at these board indices: {valid_moves}.
Your past moves were: {self.past_moves}.
Choose one move from the list of available moves.

###FORMAT###
Your response must be a single number representing the board index you choose. For example: 4
"""
        
        # Call the API to get the suggested move
        api_response = self._call_gemini_api(prompt)
        
        # --- Parse and Validate the API Response ---
        try:
            # Convert the string response to an integer
            chosen_move = int(api_response)
            # IMPORTANT: Check if the AI's choice is a valid move
            if chosen_move in valid_moves:
                self.past_moves.append(chosen_move)
                self.board[chosen_move] = self.marker
                return chosen_move
            else:
                # The AI chose an invalid spot, so we fall back
                print(f"Warning: Gemini suggested an invalid move ({chosen_move}). Falling back to a random move.")
                chosen_move = random.choice(valid_moves)
                self.past_moves.append(chosen_move)
                self.board[chosen_move] = self.marker
                return chosen_move
        except (ValueError, TypeError):
            # The API response was not a number, so we fall back
            print(f"Warning: Could not parse Gemini response ('{api_response}'). Falling back to a random move.")
            chosen_move = random.choice(valid_moves)
            self.past_moves.append(chosen_move)
            self.board[chosen_move] = self.marker
            return chosen_move

        
if __name__ == "__main__":
    ai = AI("O")
    
    board = ["X", "", "",
             "", "", "",
             "", "", ""]
    
    while True:

        move = ai.friendly_move(board)
        if move is None:
            print("No move found, game over or invalid state.")
            break
        
        print(f"AI ({ai.marker}) plays at index {move}")
        board[move] = ai.marker

        print(get_nexus_comment(board_state=board, ai_marker=ai.marker, human_marker="X" if ai.marker == "O" else "O", ai_move=move))
        print("\nCurrent board:")
        for i in range(3):
            print(board[i*3:(i+1)*3])
            
        if all(cell != "" for cell in board):
            print("Board full, game over.")
            break
        
        player_move = int(input("Enter your move (0-8): "))
        if board[player_move] != "":
            print("Invalid move, cell already taken.")
            continue
        
        board[player_move] = "O" if ai.marker == "X" else "X"