"""Fails on an image in the built site whose path doesn't lead to a file in
it, such as one missing the site's base path. Hugo writes whatever path a
render hook gives, so the build can't catch one.

Usage: check_site_images.py SITE_FOLDER BASE_URL
"""
import os
import re
import sys
from urllib.parse import unquote, urljoin, urlparse

IMAGE = re.compile(r"<img\b[^>]*?\ssrc=\"([^\"]+)\"")

site, base_url = sys.argv[1], sys.argv[2]
base_path = urlparse(base_url).path
errors = []
for root, _, names in os.walk(site):
    for name in sorted(n for n in names if n.endswith(".html")):
        page = os.path.join(root, name)
        page_url = base_path + os.path.relpath(page, site).replace(os.sep, "/")
        with open(page, encoding="utf-8") as file:
            sources = IMAGE.findall(file.read())
        for source in sources:
            url = urlparse(urljoin(page_url, source))
            if url.scheme or url.netloc:
                continue
            if not url.path.startswith(base_path):
                errors.append(f"{page}: image {source} is outside the site's base path {base_path}")
            elif not os.path.isfile(os.path.join(site, unquote(url.path[len(base_path):]))):
                errors.append(f"{page}: image {source} isn't in the site")
if errors:
    sys.exit("\n".join(errors))
