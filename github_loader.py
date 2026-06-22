import requests
ALLOWED_EXTENSIONS = (".py", ".md", ".txt", ".js", ".ts", ".json", ".java", ".cpp", ".c", ".h")


def parse_github_url(repo_url: str):

    repo_url = repo_url.rstrip("/")
    parts = repo_url.split("/")
    owner = parts[-2]
    repo = parts[-1]
    return owner, repo


def get_repo_files(owner: str, repo: str, branch: str = "main"):
    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
    response = requests.get(url)

    if response.status_code != 200:
        url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/master?recursive=1"
        response = requests.get(url)

    data = response.json()
    tree = data.get("tree", [])

    file_paths = []
    for item in tree:
        if item["type"] == "blob" and item["path"].endswith(ALLOWED_EXTENSIONS):
            file_paths.append(item["path"])

    return file_paths


def get_file_content(owner: str, repo: str, file_path: str, branch: str = "main"):

    raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{file_path}"
    response = requests.get(raw_url)

    if response.status_code != 200:
        raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/master/{file_path}"
        response = requests.get(raw_url)

    if response.status_code == 200:
        return response.text
    return None


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def load_repo_and_chunk(repo_url: str, max_files: int = 30):

    owner, repo = parse_github_url(repo_url)
    file_paths = get_repo_files(owner, repo)

    # Limit how many files we process, so it doesn't take forever
    file_paths = file_paths[:max_files]

    all_chunks = []
    all_sources = []

    for path in file_paths:
        content = get_file_content(owner, repo, path)
        if not content:
            continue

        chunks = chunk_text(content)
        for chunk in chunks:
            all_chunks.append(chunk)
            all_sources.append(path)

    return all_chunks, all_sources