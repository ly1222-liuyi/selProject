import os

def tail(filename, lines=200):
    try:
        with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
            all_lines = f.readlines()
            return ''.join(all_lines[-lines:])
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    print(tail('debug_scanner.log'))
