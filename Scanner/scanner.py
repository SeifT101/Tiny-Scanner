from enum import Enum
import sys

class TokenType(str, Enum):
    SEMICOLON = ';'
    IF = 'if'
    THEN = 'then'
    ELSE = 'else'
    END = 'end'
    REPEAT = 'repeat'
    UNTIL = 'until'
    IDENTIFIER = 'IDENTIFIER'
    ASSIGN = ':='
    READ = 'read'
    WRITE = 'write'
    LESSTHAN = '<'
    EQUAL = '='
    PLUS = '+'
    MINUS = '-'
    MULT = '*'
    DIV = '/'
    OPENBRACKET = '('
    CLOSEDBRACKET = ')'
    NUMBER = 'NUMBER'
    EOF = 'EOF'
    INVALID = 'INVALID'

class State(Enum):
    START = 0
    INASSIGN = 1
    INCOMMENT = 2
    INNUM = 3
    INID = 4
    DONE = 5
    ERROR = 6

class Token:
    def __init__(self, tokenvalue: str, tokentype: TokenType):
        self.tokenvalue = tokenvalue
        self.tokentype = tokentype

    def __repr__(self):
        return f"Token(tokenvalue={self.tokenvalue!r}, tokentype={self.tokentype.name})"


KEYWORDS = {
    'if': TokenType.IF,
    'then': TokenType.THEN,
    'else': TokenType.ELSE,
    'end': TokenType.END,
    'repeat': TokenType.REPEAT,
    'until': TokenType.UNTIL,
    'read': TokenType.READ,
    'write': TokenType.WRITE,
}

SPECIAL_SYMBOLS = {
    ';': TokenType.SEMICOLON,
    ':=': TokenType.ASSIGN,
    '+': TokenType.PLUS,
    '-': TokenType.MINUS,
    '*': TokenType.MULT,
    '/': TokenType.DIV,
    '(': TokenType.OPENBRACKET,
    ')': TokenType.CLOSEDBRACKET,
    '=': TokenType.EQUAL,
    '<': TokenType.LESSTHAN,
}

def get_token(file):
    state = State.START
    lexeme = '' 
    tokentype = None
    while(state != State.DONE and state != State.ERROR):
        char = file.read(1)
        if state == State.START:
            if char.isspace():
                continue
            elif char.isalpha():
                lexeme += char
                state = State.INID
            elif char.isdigit():
                lexeme += char
                state = State.INNUM
            elif char == ':':
                lexeme += char
                state = State.INASSIGN
            elif char == '{':
                state = State.INCOMMENT
            elif char == '':
                tokentype = TokenType.EOF
                state = State.DONE
            else:
                lexeme += char
                if lexeme in SPECIAL_SYMBOLS:
                    tokentype = SPECIAL_SYMBOLS[lexeme]
                    state = State.DONE
                else:
                    state = State.ERROR

        elif state == State.INASSIGN:
            if char == '=':
                lexeme += char
                tokentype = TokenType.ASSIGN
                state = State.DONE
            else:
                state = State.ERROR

        elif state == State.INCOMMENT:
            if char == '}':
                state = State.START
            elif char == '':
                tokentype = TokenType.EOF
                state = State.DONE
            else:
                continue

        elif state == State.INNUM:
            if char.isdigit():
                lexeme += char
            else:
                if(char != ''):
                    file.seek(file.tell() - 1)
                tokentype = TokenType.NUMBER
                state = State.DONE
        
        elif state == State.INID:
            if char.isalpha():
                lexeme += char
            else:
                if(char != ''):
                    file.seek(file.tell() - 1)
                if lexeme in KEYWORDS:
                    tokentype = KEYWORDS[lexeme]
                    state = State.DONE
                else:
                    tokentype = TokenType.IDENTIFIER
                    state = State.DONE
    
    if state == State.DONE:
        return Token(lexeme, tokentype)
    
    elif state == State.ERROR:
        return Token(lexeme, TokenType.INVALID)


def scan_file(filename):
    global has_errors
    has_errors = False
    tokens = []
    with open(filename, 'r') as file:
        while True:
            token = get_token(file)
            if token.tokentype == TokenType.EOF:
                break
            elif token.tokentype == TokenType.INVALID:
                print(f"Error: Invalid token '{token.tokenvalue}'")
                has_errors = True
                break
            else:
                tokens.append(token)
    return tokens


def print_tokens_table(tokens: list[Token], output_file=None):
    """Pretty-print a list of Token objects in a simple table."""
    if not tokens:
        message = "No tokens to display."
        if output_file:
            output_file.write(message + "\n")
        else:
            print(message)
        return

    headers = ("Lexeme", "Token")
    rows = [(t.tokenvalue, t.tokentype.name) for t in tokens]

    # compute column widths
    cols = list(zip(*([headers] + rows)))
    col_widths = [max(len(str(x)) for x in col) for col in cols]

    # header
    header_line = " | ".join(h.ljust(w) for h, w in zip(headers, col_widths))
    sep_line = "-+-".join("-" * w for w in col_widths)
    print(header_line)
    print(sep_line)
    for row in rows:
        print(" | ".join(str(cell).ljust(w) for cell, w in zip(row, col_widths)))
    if output_file:
        output_file.write(header_line + "\n")
        output_file.write(sep_line + "\n")
        for row in rows:
            output_file.write(" | ".join(str(cell).ljust(w) for cell, w in zip(row, col_widths)) + "\n")
  


if __name__ == "__main__":
    # Check if input file is provided
    if len(sys.argv) < 2:
        # Prompt user for input and output files
        print("Lexical Scanner")
        print("-" * 40)
        input_filename = input("Enter input file name (default: input.txt): ").strip()
        if not input_filename:
            input_filename = 'input.txt'
        
        output_filename = input("Enter output file name (default: output.txt): ").strip()
        if not output_filename:
            output_filename = 'output.txt'
    else:
        input_filename = sys.argv[1]
        output_filename = sys.argv[2] if len(sys.argv) > 2 else 'output.txt'
    
    try:
        # Scan the input file
        tokens = scan_file(input_filename)
        
        # Write results to output.txt
        with open(output_filename, 'w') as output_file:
            print_tokens_table(tokens, output_file)
        
        print(f"Scanning complete{" with errors" if has_errors else ""}! Results written to {output_filename}")
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_filename}' not found.")
    except Exception as e:
        print(f"Error: {e}")
    
    input("\nPress Enter to exit...")
        