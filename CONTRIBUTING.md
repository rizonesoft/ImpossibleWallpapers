# Contributing

## Is a wallpaper wrong or missing?

Open an issue with its name, or with what you need and where you would use it. A picture or a recording of the fault helps more than a long description.

## Do you want to improve something?

Open an issue first when the change is large. Then send a pull request:

- Keep one subject in one pull request, and say what a visitor or user notices.
- Send your own work only. Nothing may be traced, sampled or copied from another set, also not from one that allows it.
- Add a test that fails without your change.
- Files that a tool makes are made by that tool, never by hand.

## How do I run it?

```
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests
python3 tools/website.py --out build/site
python3 -m http.server --directory build/site
```

## How do I make a release?

A picture that is replaced, added or taken away gets a release: an archive with all originals, one for each design with every size, a file for each system that changes with the day, and checksums.

1. Raise `version` in [`family.json`](family.json), and write what changed at the top of [`CHANGELOG.md`](CHANGELOG.md).
2. Look at it: `python3 tools/release.py --check` and `python3 tools/release.py --out build/release`.
3. Commit and push. When its tests are green and the website shows it, push the tag:

```
git tag v1.0.0
git push origin v1.0.0
```

GitHub then checks the tag, tests its commit, unpacks the archives on Windows, Mac and Linux, uses the files that change with the day on each system, signs where they come from, puts them into a draft, reads every file back and only then makes the release public. The website and the README name it a few minutes later; `gh workflow run drift.yml` looks at once.

**What do I do when it fails?** Look at [the releases](https://github.com/rizonesoft/ImpossibleWallpapers/releases) first.

- **The version is not there, and the run broke off:** nothing is public. Start the run again; it replaces its own draft.
- **The version is not there, and the tag was wrong:** take the tag away, `git push origin --delete v1.0.1` and `git tag -d v1.0.1`, and push the right one.
- **The version is not there, and a file or a check was wrong:** take the tag away in the same way, repair, commit, and push the tag again. Nobody got the version, so its number is still free.
- **Somebody's draft is in the way:** the run names whose it is. Ask them, or delete it on the page of the releases.
- **The version is there, and the run is red:** start the run again. It reads the release back, changes nothing, and says whether it is what was built.
- **The version is there and is wrong:** never move its tag and never change its files. Publish the next version, and say in its notes what was wrong.

By contributing you agree that your work is under [CC BY 4.0](LICENSE) for a picture and [MIT](LICENSE-CODE) for code, and to the [code of conduct](CODE_OF_CONDUCT.md).
