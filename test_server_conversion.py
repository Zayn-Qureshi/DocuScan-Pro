import mammoth
from xhtml2pdf import pisa
import os

input_file = os.path.abspath("test_real.docx")
output_file = os.path.abspath("test_server_output.pdf")

print(f"Testing SERVER-COMPATIBLE conversion of {input_file}...")

try:
    # Step 1: DOCX -> HTML
    with open(input_file, "rb") as docx_file:
        result = mammoth.convert_to_html(docx_file)
        html_content = result.value
        print("DOCX -> HTML successful")

    # Step 2: HTML -> PDF
    with open(output_file, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)

    if not pisa_status.err:
        print(f"Success! PDF created at {output_file}")
        print(f"Size: {os.path.getsize(output_file)} bytes")
    else:
        print("Error: PDF generation failed")

except Exception as e:
    print(f"Conversion failed: {e}")
