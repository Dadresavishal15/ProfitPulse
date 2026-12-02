import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run(cmd):
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)

if __name__ == "__main__":
    run([sys.executable, "python/generate_data.py"])
    run([sys.executable, "python/clean_data.py"])
    run([sys.executable, "python/validate_data.py"])
    run([sys.executable, "python/build_excel.py"])
    run([sys.executable, "python/build_data_dictionary.py"])
    run([sys.executable, "python/build_case_study_pdf.py"])
    print("All steps completed. Run: streamlit run app/Home.py")
