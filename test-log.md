
# Crop Yield Advisory Assistant – Test Log

| Test No. | Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| 1 | Upload valid CSV file | File uploads successfully | CSV uploaded successfully | PASS |
| 2 | Upload CSV with missing columns | Show missing column names | Missing columns displayed | PASS |
| 3 | Upload empty CSV file | Show empty file error | Error displayed without crashing | PASS |
| 4 | Load sample dataset | Display 120 farm records | Sample dataset loaded | PASS |
| 5 | Calculate district average | Display average yield by district | Average calculated using Pandas | PASS |
| 6 | Identify low-yield farms | Identify farms below 80% of district average | Low-yield farms displayed | PASS |
| 7 | Crop-wise yield analysis | Display average yield for each crop | Crop chart displayed | PASS |
| 8 | Generate English advisory | Generate an advisory for selected farm | English advisory generated | PASS |
| 9 | Generate Tamil translation | Translate advisory into Tamil | Tamil advisory generated | PASS |
| 10 | Generate farmer questions | Generate four questions in English and Tamil | Questions generated | PASS |
| 11 | Groq API connection | Connect successfully to Groq | Connection successful | PASS |
| 12 | Upload wrong CSV format | Display a clear error | Missing columns identified | PASS |
