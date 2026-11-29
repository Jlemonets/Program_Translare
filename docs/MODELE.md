# Modele

Modelele mari nu sunt incluse în repository. Se descarcă automat de la Hugging Face la prima rulare.

| Model | Rol | Unde este folosit |
|---|---|---|
| `Helsinki-NLP/opus-mt-en-ro` | baseline EN→RO | `baseline/`, `translate_cli.py` |
| `Helsinki-NLP/opus-mt-ROMANCE-en` | baseline RO→EN | `baseline_ro_en/`, `translate_cli.py --direction ro-en` |
| `training/model` | fine-tuning EN→RO, 20 pași | `finetune_marian.py` |
| `training/week4/model` | fine-tuning EN→RO, 300 pași | `finetune_week4.py` |

## Descărcare

```bash
py scripts\baseline_marian.py
py scripts\baseline_ro_en.py
```

Prima comandă descarcă `opus-mt-en-ro`; a doua descarcă `opus-mt-ROMANCE-en`. Fișierele ajung în cache-ul Hugging Face (`~/.cache/huggingface`).

## Regenerare

Modelele fine-tunate se pot regenera cu:

```bash
py scripts\finetune_marian.py
py scripts\finetune_week4.py
```

Checkpoint-urile și fișierele `*.safetensors` sunt excluse din git prin `.gitignore`.
