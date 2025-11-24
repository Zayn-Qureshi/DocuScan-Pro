from docx2pdf import convert
import os
import sys

input_file = os.path.abspath("test.docx")
output_file = os.path.abspath("test_output.pdf")

print(f"Testing conversion of {input_file} to {output_file}...")

if not os.path.exists(input_file):
    print(f"Error: {input_file} not found!")
    sys.exit(1)

try:
    convert(input_file, output_file)
    
    if os.path.exists(output_file):
        size = os.path.getsize(output_file)
        print(f"Success! Output file created. Size: {size} bytes")
        if size == 0:
            print("WARNING: File is empty (0 bytes)!")
    else:
        print("Error: Output file was not created.")
        
except Exception as e:
    print(f"Conversion failed with error: {e}")
    import traceback
    traceback.print_exc()
