# Evaluation (Kişi 5) – EduFlow

## ⭐ Ana script: `run_eval_app.py`
EduFlow'un **frozen service contract**'ı üzerinden ölçer (`extract_text`, `generate_summary`,
`generate_quiz`, `evaluate_quiz`). Aynı script baseline'ı ve takımın sistemini **aynı yöntemle** ölçer.

```
python run_eval_app.py
```
`.env` içinde:
| Ayar | Anlamı |
|---|---|
| `SERVICES=baseline` | `contract_baseline.py` (basic prompting) |
| `SERVICES=team` | takımın `shared/services.py` (bu klasör repoda `evaluation/` olarak durmalı) |
| `SERVICES=mock` | takımın `mock_data.py` (sadece test) |
| `QUIZ_COUNT=5` | quiz başına soru |
| `EVAL_LEVELS=Beginner,Intermediate,Advanced` | ölçülecek seviyeler |

Ölçülenler: özet (faithful / coverage / level_fit), sorular (grounded / answer_correct / clarity /
difficulty_match), feedback (grading ve score tutarlılığı, seviye kuralı, açıklama doğruluğu/faydası),
süreler ve token kullanımı. Sonuçlar: `results/app_<SERVICES>/`.
Yarıda kalırsa tekrar çalıştır: `cache.json` sayesinde kaldığı yerden devam eder.

**Kota:** 3 materyal × 3 seviye = tutor modeli ~18 istek + judge modeli ~17 istek.
Free tier'da model başına günde ~20 istek: günde 1 tam çalıştırma.

## Kişi 1 için: baseline'ı gerçek backend olarak kullanmak
`shared/services.py`:
```python
from evaluation.contract_baseline import extract_text, generate_summary, generate_quiz, evaluate_quiz
```
Contract'a uygun: `correct_index` dışarı verilmez, hatalar `ValueError`, `next_level` kuralı mock ile aynı.
Gerekenler: `pip install openai pypdf` ve `evaluation/.env` (key, `TUTOR_MODEL`).



## (Eski) run_eval.py – serbest metin grading testi

## Kurulum
```
pip install -r requirements.txt
python run_eval.py
```
Şu an **mock** (sahte) fonksiyonlarla çalışıyor. Çıkan sayılar **sahte**: rapora koymayın.

## Dosyalar
| Dosya | Ne işe yarar |
|---|---|
| `baseline_tutor.py` | **Baseline** tutor: prompting-only (RAG yok). Takımın sistemiyle karşılaştırılır (R5) |
| `llm.py` | Ortak Gemini çağrısı: .env okuma, bekleme, 429/503 tekrar deneme |
| `materials.py` | PPTX / PDF / TXT okuma |
| `mock_tutor.py` | Sahte `generate_quiz` ve `grade_answer`. İçinde Kişi 1 ile anlaşılacak **interface** yazıyor |
| `judge.py` | LLM-as-judge prompt'ları (soru kalitesi + feedback kalitesi) |
| `run_eval.py` | Tüm testleri çalıştırır, `results/` klasörüne CSV yazar |
| `data/materials/` | Test materyalleri (PDF veya TXT) |
| `data/student_answers.csv` | Grading testi: soru, doğru cevap, öğrenci cevabı, gerçekten doğru mu (True/False) |

## Gerçek API ile judge
`env.example.txt` dosyasını kopyala, adını `env.txt` yap ve key'i yaz. `env.txt` **asla GitHub'a gitmez** (`.gitignore` içinde).
`env.txt` içinde `JUDGE_MODE=api` olduğu için `python run_eval.py` artık gerçek judge'ı kullanır.

## Gerçek tutor koduna bağlama
`run_eval.py` içinde:
```python
from mock_tutor import generate_quiz, grade_answer
```
satırını Kişi 1'in modülüyle değiştir.

## Hangi tutor ölçülecek?
`.env` içinde `TUTOR=` satırı:
- `mock` → sahte fonksiyonlar (test)
- `baseline` → `baseline_tutor.py`, model `TUTOR_MODEL`
- `team` → takımın `tutor.py` dosyası (aynı fonksiyon isimleriyle)

Sonuçlar `results/<TUTOR>/` klasörüne yazılır, böylece baseline ve takım sonuçları karşılaştırılabilir.

## Free tier kotası
Bir tam çalıştırma: tutor modeli ~13 istek + judge modeli ~13 istek.
Free tier'da model başına **günde ~20 istek** var: aynı gün 1'den fazla tam çalıştırma yapma.
Tutor ve judge **farklı modeller** olmalı (hem kota hem tarafsızlık için).
