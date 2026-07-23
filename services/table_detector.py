import json
from docx import Document
import pdfplumber


def extract_tables_from_pdf(file_path: str) -> list:
  """Opens a PDF, finds all tables, and returns them as a list of dicts."""
  tables = []
  try:

    #open pdf page by page
    with pdfplumber.open(file_path) as pdf:
      for page_num, page in enumerate(pdf.pages, start=1):
        for idx, table in enumerate(page.extract_tables() or []):
          if table:
            tables.append(format_table(table, page_num, idx))
  except Exception as e:
    print(f"PDF Error: {e}")
  return tables


def extract_tables_from_docx(file_path: str) -> list:
  """Opens a Word document, finds all tables, and returns them as a list of dicts."""
  tables = []
  try:
    doc = Document(file_path)
    for idx, table in enumerate(doc.tables):
      table_data = [[cell.text for cell in row.cells] for row in table.rows]
      tables.append(format_table(table_data, page_num=1, table_idx=idx))
  except Exception as e:
    print(f"Word Error: {e}")
  return tables


def format_table(table: list, page_num: int, table_idx: int) -> dict:
  """Cleans table data and matches your database columns."""
  num_rows = len(table)
  num_columns = max(len(row) for row in table) if table else 0

  # Convert table into JSON text using first row as headers
  structured_json = []
  if table and len(table) >= 2:
    headers = table[0]
    for row in table[1:]:
      row_dict = {
          headers[i]: row[i] if i < len(row) else "" for i in range(len(headers))
      }
      structured_json.append(row_dict)

  return {
      "page_number": page_num,
      "table_index": table_idx,
      "num_rows": num_rows,
      "num_columns": num_columns,
      "structured_data": json.dumps(structured_json),
  }