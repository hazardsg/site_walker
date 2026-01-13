# Site Walker for NotebookLM

A command-line Python utility that "walks" (crawls) a website to generate a clean, unique list of URLs.

This is specifically designed to help users gather source links for **Google NotebookLM** or other LLM context windows. It includes features to restrict crawling to specific documentation versions or subfolders.

## Prerequisites

* Python 3.6 or higher
* Internet connection

## Installation & Setup (Using venv)

It is best practice to run Python scripts in a virtual environment. Here is how to set it up:

### 1. Create the Virtual Environment
Open your terminal (or Command Prompt) in the folder where you saved the script and run:

```bash
python -m venv venv
```

### 2. Activate the Environment

* **Windows:**
    ```bash
    venv\Scripts\activate
    ```
* **macOS / Linux:**
    ```bash
    source venv/bin/activate
    ```
*(You will know it worked when you see `(venv)` appear at the start of your command line)*

### 3. Install Dependencies
Install the required libraries (`requests` and `beautifulsoup4`) using pip:

```bash
pip install requests beautifulsoup4
```

---

## Usage

The basic command syntax is:

```bash
python site_walker.py [URL] [OPTIONS]
```

### Options

| Flag | Description | Default |
| :--- | :--- | :--- |
| `url` | **Required.** The website URL to start crawling from. | N/A |
| `-r`, `--restrict` | **Recommended.** Restrict the crawler to the starting path/folder only. | `False` |
| `-m`, `--max` | The maximum number of pages to find before stopping. | `50` |
| `-o`, `--output` | The name of the file to save the list to. | `site_urls.txt` |
| `-h`, `--help` | Show the help message and exit. | N/A |

---

## Examples

### 1. Basic Crawl (Whole Website)
Crawls the entire domain (up to 50 pages) starting from the homepage.
```bash
python site_walker.py https://example.com
```

### 2. Documentation Specific (The "NotebookLM" Use Case)
If you want to map a specific version of documentation (e.g., Arista AVD 5.7) and ignore the rest of the site:

```bash
python site_walker.py https://avd.arista.com/5.7/index.html --restrict --max 200
```
* **Logic:** Because `--restrict` is used, the script detects the `/5.7/` folder. It will strictly crawl pages inside `/5.7/` and ignore links to `/4.x/` or the main blog.

### 3. High Volume Crawl
To map a larger site and save to a specific file:
```bash
python site_walker.py https://docs.python.org/3/ --max 500 --output python_docs.txt
```

---

## Loading into NotebookLM

1.  Run the script to generate `site_urls.txt`.
2.  Open **NotebookLM**.
3.  Click **Add Source** -> **Website**.
4.  Open `site_urls.txt` and copy/paste the URLs into the source box.
    * *Note: If you have hundreds of links, paste them in batches of 10-20 for best performance.*

## Troubleshooting

* **"Error fetching...":** The script will print errors to the console if a specific page fails (404, timeout), but it will continue crawling other links.
* **Infinite Loop?** The script automatically stops when it hits the `--max` limit (default 50) to prevent running forever.
* **Missing Links?** Some modern websites (Single Page Apps/React) load links using JavaScript. This script uses a static request method. If it fails to find links, the site may require a full browser driver (like Selenium), which is outside the scope of this lightweight script.