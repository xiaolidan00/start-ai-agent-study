import requests
import time
import random
from bs4 import BeautifulSoup
import trafilatura
from urllib.parse import quote_plus
"""
pip install beautifulsoup4 trafilatura
"""


# ================= 纯网页爬取搜索引擎 =================
def scrape_search_results(query: str, num_results: int = 3) -> list[dict]:
    """爬取 Bing 搜索结果页"""
    url = f"https://cn.bing.com/search?q={quote_plus(query)}&count={num_results}"
    headers = {
        "User-Agent":
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Accept-Language":
        "zh-CN,zh;q=0.9,en;q=0.8",
    }

    results = []
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        items = soup.select("li.b_algo")

        for item in items[:num_results]:
            a_tag = item.select_one("h2 a")
            snippet_tag = item.select_one(".b_caption p")
            if a_tag and a_tag.get("href"):
                results.append({
                    "title":
                    a_tag.get_text(strip=True),
                    "url":
                    a_tag["href"],
                    "snippet":
                    snippet_tag.get_text(strip=True) if snippet_tag else ""
                })
    except Exception as e:
        print(f"❌ 搜索爬取失败 ({query}): {e}")

    return results


def scrape_page_content(url: str) -> str:
    """爬取网页正文"""
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return ""
        text = trafilatura.extract(downloaded,
                                   include_comments=False,
                                   include_tables=True)
        return text if text else ""
    except Exception:
        print(f'{url}获取内容失败')
        return ""


def search_with_keywords(keywords: list[str],
                         results_per_keyword: int = 3) -> str:
    """用提取的关键词逐个搜索，合并去重后返回上下文"""
    all_contexts = []
    seen_urls = set()
    idx = 0

    for kw in keywords:
        key = kw.replace(" ", "")
        print(f"\n🔍 正在搜索关键词: {key}")
        results = scrape_search_results(key, num_results=results_per_keyword)

        for result in results:
            if result["url"] in seen_urls:
                continue
            seen_urls.add(result["url"])
            idx += 1

            print(f"  📄 [{idx}] 提取: {result['title']}")
            content = scrape_page_content(result["url"])
            if not content:
                content = result["snippet"]

            if content:
                all_contexts.append(f"# 资料{idx}: {result['title']}\n{content}")

        # ⚠️ 反爬保护：每次搜索间随机延迟
        time.sleep(random.uniform(2, 4))

    return "\n\n".join(all_contexts)


print(search_with_keywords(['LLM', 'AI Agent']))
