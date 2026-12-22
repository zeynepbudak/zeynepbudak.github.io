# zeynepbudak.github.io

My personal website: statistics and research, teaching, Zebu Digitals and my blog.
It is built with [Quarto](https://quarto.org) and has an English and a Turkish version.

**Live site:** https://zeynepbudak.github.io

## How to edit a page

1. Open the file of the page on GitHub and click the ✏️ (edit) button.
2. Change the text and click **Commit changes**.
3. After 1–2 minutes the site is updated (see the **Actions** tab).

Every page exists twice, with the same file name: English in `en/`, Turkish in `tr/`.

| Page | File |
|---|---|
| Home | `index.qmd` |
| About & CV | `about.qmd` |
| Research | `research.qmd` |
| Industry experience | `experience.qmd` |
| Data projects | `projects.qmd` |
| Content & social media | `content.qmd` |
| Services | `services.qmd` |
| Lessons | `lessons/index.qmd` |
| Blog page text | `blog/index.qmd` |
| Contact | `contact.qmd` |
| Menu and footer | `_quarto.yml` |

Colours and fonts for both languages are in `shared/theme.scss`.
Pictures go in `en/img/` and `tr/img/`.

## Blog posts from Medium

You only write on Medium. Once a day, GitHub reads the Medium feed and adds new posts to the site
with their full text. To add a new post at once, open **Actions → Build and publish the website → Run workflow**.

The list of posts is in `data/posts.json`. There you can change a post's summary (`en`, `tr`)
or its categories. The full texts are saved in `data/medium/`.

## Preview on your own computer

Install [Quarto](https://quarto.org/docs/get-started/), then run:

```bash
quarto preview en     # English site
quarto preview tr     # Turkish site
./build.sh            # both languages together in _site/
```
