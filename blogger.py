
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib  import Path

try:
    import markdown
except ModuleNotFoundError:
    print("You must install the markdown package for Python.")
    print("Try running: python3 -m pip install markdown")
# If the user responds with any of these, they will be treated as a yes.
agrees = ["y", "yes", '']

# guard clauses
if len(sys.argv) < 2:
    print("No file specified — please specify a file to transpile. Type 'help' to get a help message.")
    sys.exit(1)


def print_help_message():
    print("""
Blogger is a CLI to manipulate (upload, remove, edit) blog posts.
Below is a rough and brief guide of Blogger's usage. 
You can see a more thorough overview here: https://github.com/Pacsfury/Pacsfury-s-blog/blob/main/blogger.md
    
|> to upload a post: blogger <file.md>
|> to remove a post: blogger remove <post_id>
|> to edit a post: blogger edit <post_id>
    """)


if sys.argv[1] == "help":
    print_help_message()
    sys.exit(0)

# If not being run in the right directory
if not os.path.exists("blogs.json"):
    print("Blogger is intended to be run in the blogs directory. "
        "Please cd into that directory and then rerun Blogger.")
    sys.exit(1)


def run_git_actions(message):
    subprocess.run(["git", "add", "blogs.json"])
    subprocess.run(["git", "commit", "-m", message])
    subprocess.run(["git", "push"])


def read_blogs():
    with open("blogs.json", "r", encoding="utf-8") as r:
        return json.load(r)


def write_to_blogs(blogs):
    with open("blogs.json", "w", encoding="utf-8") as w:
        json.dump(blogs, w, indent=2)


def blogs_has_post(post_id):
    return any(b["id"] == post_id for b in read_blogs()["blogs"])


def remove_post(post_id):
    blogs_content = read_blogs()

    # ask for confirmation if the post exists
    if blogs_has_post(post_id):
        confirmation = input(f"Are you sure you want to remove {post_id}? [Y/n] ").lower()
        if confirmation not in agrees:
            sys.exit(0)

    # There's no need for an else branch here.
    # If the post doesn't exist, there's nothing to delete, and thus the function returns false.

    kept    = [b for b in blogs_content["blogs"] if b["id"] != post_id]
    removed = len(blogs_content["blogs"]) - len(kept)

    if removed:
        blogs_content["blogs"] = kept; write_to_blogs(blogs_content)
        return True
    else:
        return False


# blogger remove <post>
if len(sys.argv) == 3 and sys.argv[1] == "remove":
    post_id = sys.argv[2]
    if remove_post(post_id):
        print("Successfully removed post.")
        print("Would you like to run the needed git actions? [Y/n]")
        if input().strip().lower() in agrees:
            run_git_actions(f"removed post: {post_id}")
            print("Successfully ran git actions! Your changes should be saved.")
            sys.exit(0)
        else:
            print(f"Understood. "
                  f"The suggested next steps are to run `git add blogs.json`, "
                  f"`git commit -m 'removed post: {post_id}'`, and `git push`"
            )
            sys.exit(0)
    else:
        print("No post with that ID exists — "
              "consider checking your spelling, and remember this searches by ID, not title.")
        sys.exit(1)

if len(sys.argv) == 2 and sys.argv[1] == "remove":
    print("Please specify a post ID to remove.")
    sys.exit(1)

if len(sys.argv) == 2 and sys.argv[1] == "edit":
    print("Please specify a post ID to edit.")
    sys.exit(1)


# opens up a text editor so the user can edit the given text — to be used in edit_post
def open_in_editor(text):
    editor = os.environ.get("EDITOR", "nano")  # respect $EDITOR, fall back to nano

    with tempfile.NamedTemporaryFile(suffix=".tmp", mode="w", delete=False, encoding='utf-8') as f:
        f.write(text)
        tmp_path = f.name

    try:
        subprocess.run([editor, tmp_path], check=True)
        with open(tmp_path, encoding="utf-8") as f:
            return f.read()
    finally:
        os.unlink(tmp_path)


# edit the contents of a given post
def edit_post(post_id):
    if not blogs_has_post(post_id):
        print(f"No post with ID {post_id} exists. Remember that we search by ID, not title.")
        sys.exit(1)

    blogs_content = read_blogs()
    target_post   = next(b for b in blogs_content["blogs"] if b["id"] == post_id)

    original_content = target_post["content"]
    new_content = open_in_editor(original_content)

    # Write new_content to the post and whatnot
    target_post["content"] = new_content; write_to_blogs(blogs_content)

    print("Successfully edited the post! Remember to commit your changes!")


if len(sys.argv) == 3 and sys.argv[1] == "edit":
    edit_post(sys.argv[2]); sys.exit(0)

given_file = sys.argv[1]

if not os.path.exists(given_file):
    print(f"File {given_file} does not exist."); sys.exit(1)

if os.path.getsize(given_file) == 0:
    print(f"File {given_file} is empty."); sys.exit(1)

# if extension isn't .md
# we let the user choose to keep going, however, because extensions are just a construct.
if not Path(given_file).suffix.lower() == ".md":
    print("Looks like you didn't pass in a markdown file. "
          "Are you sure you want to use this file? File: ", given_file)
    if input("Are you sure? [Y/n] ").strip().lower() not in agrees:
        sys.exit(0)


# Turn markdown into html
def get_html(file):
    with open(file, "r", encoding="utf-8") as f:
        content = f.read()
    return markdown.markdown(content)


# Generate an ID from a post's title.
# This is especially needed so we don't have to ask the user for an ID
def get_id_from_title(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def get_title_from_filename(filename):
    return filename.replace("-", " ").capitalize()


# This will become the default title
filename = get_title_from_filename(Path(given_file).stem)

# gather information
given_title = input(f"What would you like to title this post? (default: {filename})\n~> ")
tags        = input("List the tags you would like to attach, separated by a comma (type 'n' to skip tags).\n~> ")

# If the user just hits enter, then we use the default title
if given_title.strip() == "":
    given_title = filename

if tags.lower() == "n":
    tags = []
else:
    tags = [t.strip() for t in tags.split(",") if t.strip()]

# Gather and source all data needed for a post
post_date = date.today().strftime('%Y-%m-%d')
post_id   = get_id_from_title(given_title)
content   = get_html(given_file)

# This is just a placeholder message for now
# It's mostly fine inasmuch as this is such a rare case and nobody is psychotic enough to make a title only '!!!'
if post_id == "":
    print("Something went wrong when processing your post ID."); sys.exit(1)

# Remove duplicates, although no same man would add duplicate tags.
tags = list(dict.fromkeys(tags))

# You can either set the author name as the BLOGGER_AUTHOR environment variable,
# or you will be prompted for it.
author_name = os.getenv("BLOGGER_AUTHOR", None)
if author_name is None:
    author_name = input("What is your name? To add co-authors, use a comma (used for attribution)\n~> ")

    # Same deal as above — if you don't like the terse response, don't be a fucking prick.
    if author_name.strip() == "":
        print("Please provide a name"); sys.exit(1)

authors = author_name.split(',')
authors = [author.strip() for author in authors]

post = {
    "id": post_id,
    "title": given_title,
    "date": post_date,
    "tags": tags,
    "content": content,
    "authors": authors
}

blogs_content = read_blogs()

# TODO: we should just do this in a loop;
#   It's stupid to throw away all of the other data just from one bad piece.
if any(b["title"] == given_title for b in blogs_content["blogs"]):
    print("A post already exists with that title. Please choose a different one.")
    sys.exit(1)

# append post to the blogs array
blogs = blogs_content["blogs"]

# Check for a duplicate post
if any(b["id"] == post_id for b in blogs):
    print("Looks like you're trying to upload a duplicate post.")
    print("A post with that ID already exists.")
    sys.exit(1)

# Insert the post at the top
blogs.insert(0, post)

write_to_blogs(blogs_content)

print("Successfully uploaded post!")

print("Would you like to run the needed git actions? [Y/n]")
if input().strip().lower() in agrees:
    run_git_actions(f"added post: {given_title}")
    print("Successfully ran git actions! Your post should be live now.")
else:
    print(
        f"Understood. The suggested next steps are to run",
        f" `git add blogs.json`, `git commit -m 'added post: {given_title}'`, and `git push`"
    )
