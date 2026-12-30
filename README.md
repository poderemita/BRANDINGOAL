<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo.png" alt="BRANDINGOAL" width="520">
  </picture>
</p>

# BRANDINGOAL

BRANDINGOAL is a Codex skill for creating a visual identity and applying it across images, logos, icons, and documents. Start with a brief, a website, a reference image, or an existing brand guide.

A logo might appear on a website, a social post, and a sales deck at three different sizes. BRANDINGOAL keeps the approved colors, typography, and artwork consistent while adapting the layout to each format. It also records which files have been reviewed so an edit doesn't silently inherit an earlier approval.

## Who it's for

| Audience | What you can create |
| --- | --- |
| Founders and brand designers | Brand guidelines, color palettes, type systems, and reusable design tokens |
| Marketing teams and content creators | Campaign images, product visuals, social posts, and banners |
| Graphic and product designers | Logos, wordmarks, icons, favicons, and interface components |
| Sales, operations, and education teams | Branded PDF guides, Word documents, Excel workbooks, and PowerPoint presentations |

## Get started

Clone the repository into your personal skills directory. The following commands use PowerShell.

```powershell
git clone https://github.com/poderemita/BRANDINGOAL.git "$HOME/.agents/skills/brandingoal"
```

In Codex, try a request like this one.

> $brandingoal Use our approved logo and website colors to create a one-page PDF product sheet and a matching square social post. Keep the product name and price exactly as supplied.

The default language is **American English (en-US)**. Request another language for any individual deliverable. Names and verbatim copy stay as supplied.

## Check your files

For local quality checks, use Python 3.12 in a virtual environment. From the repository root, run the following commands.

```sh
python -m pip install -r requirements.txt
python scripts/brandingoal.py doctor
python scripts/brandingoal.py check
python -B -m unittest discover -s tests
```

Image generation and document rendering depend on the tools available in your environment. Automated checks cover file properties and recorded evidence. Review the final design, usage rights, and destination preview before publishing.

[Skill instructions](SKILL.md) · [Project templates](assets/templates/) · [Quality checks](references/quality/control.md) · [Evaluation guide](evals/README.md)
