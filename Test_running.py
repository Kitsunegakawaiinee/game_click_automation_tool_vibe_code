import subprocess

def run_program():
  while True:
    try:
      # Replace 'main_program.py' with your actual program filename
      result = subprocess.run(["python", "program.py"])

      if(result.returncode == 1): break
    except Exception as e:
      print(f"Error: {e}")

if __name__ == "__main__":
  run_program()