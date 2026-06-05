# Phase 1: Create the raw data file
with open("grades.txt", "w") as f:
    f.write("Alice:85\nBob:42\nCharlie:90\nDavid:55\nEva:73")

# Phase 2: The custom function to parse the text data
def process_grades(filename):
    passing_students = []
    
    with open(filename, "r") as f:
        for line in f:
            # Strip out hidden newline tags (\n) and split at the colon
            name, score_str = line.strip().split(":")
            score = int(score_str)  # Turn the text score into a real number!
            
            # Filter condition
            if score >= 60:
                passing_students.append(name)
                
    return passing_students

# Run the function to catch the list of winners
passed_list = process_grades("grades.txt")

# Phase 3: Create and write the winners into the new file
with open("passed_students.txt", "w") as report:
    for student in passed_list:
        report.write(student + "\n")

# Phase 4: Your verification code to read it back!
print("Report generated successfully!")
print("--- Passed Students File Content ---")
with open("passed_students.txt", "r") as report:
    print(report.read())