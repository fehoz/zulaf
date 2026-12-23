# zulaf

Small Python command that finds and deletes dependency folders in old projects you have stopped working on.

zulaf - clean up stale dependency folders, in Python

## Motivation

It is easy to assume this is solved. Package managers put downloaded dependencies inside each project: node_modules for JavaScript, virtual environments for Python, target for Rust and Java builds. These folders grow large and stay behind long after work on the project stops, quietly filling the disk. They can be recreated from the manifest files, so they are good candidates for removal. Doing it by hand means hunting through nested directories, remembering which projects are still active, and running recursive delete commands where one wrong path destroys real work. A folder merely named vendor or target may not be disposable.

## Running it

```sh
python3 depsweep.py ~/projects
```

It takes a projects folder and lists stale dependency folders with sizes and ages, deleting them only on request.

## What it catches

- Finds node_modules, virtual environments, Rust or Maven target folders and vendor folders in projects.
- A folder is picked only when a matching manifest beside it shows it can be rebuilt.
- It is a dry run by default, and deleting asks you to type yes unless told otherwise.
- Symlinked dependency folders are ignored, and projects with recently edited files are left alone.

## Getting it

```sh
git clone https://github.com/fehoz/zulaf
```

Single file, standard library only. Works on Python 3.10 or newer.

## Flags

| Option | Effect |
|---|---|
| `--days N` | age in days before a project is stale (default 90) |
| `--only NAME` | limit to one folder name |
| `--delete` | really delete |
| `--yes` | skip the confirmation |

## Known gaps

- Age is based on file edit times, not on when a project was last used.
- It does not check whether a vendor folder is committed to git.

## Helping out

If it mis-reports something, attach the input; that is all I need.

## Sample output

```
       6 B   1087d  old/node_modules
1 stale folder(s), 6 B; 0 recent one(s) left alone
dry run: add --delete to remove them
```

## Choices made

Flags only, no config file. One file, one job.

## Questions

**Why one file?**
So it can be vendored into a repo and reviewed in a few minutes.

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**Does it work in pipelines?**
That is the main use. Check the exit code, or parse the output.

## History

- v0.1.0: initial release.

## Scope

zulaf only handles this one job. Anything outside that, such as converting formats or fixing unrelated problems, is left to other tools so the output stays small and predictable.
