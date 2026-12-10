import os

EXCLUDE_DIRS = {'.git', '.idea', '.dlt', '__pycache__', 'node_modules', 'stills'}

def example_walk(start_path):
    # Example usage with os.walk
    for root, dirs, files in os.walk(start_path):
        # Modify dirs in-place to skip excluded directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        # Process files...
        print(f"root dir = {root}")
        print(f"subdirs = {dirs}")
        print(f"non-subdir files = {files}")

        for dir in dirs:
            print(f"dir = {dir}")


if __name__ == '__main__':
    example_walk('.')