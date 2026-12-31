# Blogger

Blogger is an interface to make blogging without a server easier.
Before the advent of Blogger, we were writing raw JSON and HTML — as you could guess, that sucked.

Blogger allows you to write your posts in Markdown
and have them automatically converted to HTML and added to a JSON file.

To use Blogger, make sure you're in the blogs directory and then run:
```shell
python blogger.py <markdown file>
```

(If you're running macOS or a GNU/Linux distro then you might use `python3` instead of `python`)

Blogger will then ask you two questions, and then you'll have a new post uploaded.
New posts are added to the beginning of the posts array. 
If you're using GitHub Pages, you'll still have to commit/push the changes.

## Cheatsheet

Here's a quick reference to Blogger's commands and usage:

These examples will be invoking Blogger like `python blogger.py`, but this is unnecessary if it is already on your PATH.
I don't necessarily encourage adding Blogger to your path,
inasmuch as it doesn't really need to be called from anywhere else on your system.

Also remember that if you are on macOS or Linux then your Python interpreter will likely be named `python3`,
unless you are in a `venv` of some sort.

### Upload a post:

First, you must write your post in a Markdown file. For this example, we'll use `post.md`:

```
python blogger.py post.md
```

That's it. Uploading is the default action, so that's all you need to do. 
You'll also be asked some questions for configuration, but they're pretty simple.

### Edit a post:

To edit a post, invoke Blogger like this:

```
python blogger.py edit <id>
```

Note we aren't referring to a file — the identifier used here is an ID.

> But wait, I never specify the ID — how am I supposed to know what it is?

Well, you can either go into `blogs.json`, or, you just swap spaces with a dash. 
For example, if you uploaded a post titled "New UI redesign", the ID will be: "new-ui-redesign".

Here's another example:

`python blogger.py edit new-ui-redesign`

This will drop you into a text editor (sourced from the `EDITOR` environment variable, defaulting back to Nano)
with the post's current content. When you save your work, the post's content will be updated.

### Delete a post:

```
python blogger.py remove <id>
```

This uses the same exact method as editing a post — you identify the post by ID, not by title.
