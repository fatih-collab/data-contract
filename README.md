# Automated Data Contracts & Assertions
Jalankan dari folder `src/` dengan venv aktif:
```
pip install -r requirements.txt
python validate_pydantic.py   # uji satu record
python validate_batch.py      # batch + fail-fast + warehouse
python validate_gx.py         # Great Expectations
```
