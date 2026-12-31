import datetime
import glob
import os
import re
import google.generativeai as genai

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-3.5-flash-lite")

with open("sample_style.html", "r", encoding="utf-8") as f:
  template_html = f.read()

today = datetime.date.today()
week_label = "2nd Week" if today.day <= 15 else "4th Week"
month_year = today.strftime("%B %Y")
out_dir = f"papers/{today.strftime('%Y-%m')}_{week_label.replace(' ', '_')}"
os.makedirs(out_dir, exist_ok=True)

for qfile in glob.glob("questions_bank/*.txt"):
  base_name = os.path.splitext(os.path.basename(qfile))[0]
  with open(qfile, "r", encoding="utf-8") as f:
    raw_questions = f.read()

  prompt = f"""
    You are creating a 3-Set (SET-1 Group A, SET-2 Group B, SET-3 Group C) WBBSE/WBCHSE test paper using ONLY the questions provided below.
    Strictly follow the JavaScript `const S = [ ... ];` array structure used in the provided template.
    
    Each set must total 25 Marks:
    - भाग 1 : अति लघु उत्तरीय प्रश्न [1 × 5 = 5]
    - भाग 2 : लघु उत्तरीय प्रश्न [2 × 5 = 10]
    - भाग 3 : दीर्घ उत्तरीय प्रश्न [5 × 2 = 10]
    
    Output ONLY the valid JavaScript array `const S = [ ... ];` (no markdown backticks, no extra explanation).
    
    Questions Source ({base_name}):
    {raw_questions}
    """
  response = model.generate_content(prompt)
  new_s_block = (
      response.text.strip()
      .removeprefix("```javascript")
      .removeprefix("```js")
      .removeprefix("```")
      .removesuffix("```")
      .strip()
  )

  final_html = re.sub(
      r"const S = \[.*?\];\s*(?=const m = document\.getElementById)",
      new_s_block + "\n\n",
      template_html,
      flags=re.S,
  )
  final_html = final_html.replace(
      "अध्याय 2 : सरल ब्याज (माध्यमिक 2017–2026)",
      f"{base_name.replace('_', ' ')} ({week_label} - {month_year})",
  )

  out_path = os.path.join(out_dir, f"{base_name}.html")
  with open(out_path, "w", encoding="utf-8") as f:
    f.write(final_html)
  print(f"Created: {out_path}")
