## annotated-pixi-tomls

Illustrate how Pixi commands affect the generated TOML using Material for Mkdocs/Zensical-style code-block annotations.

![](./assets/annotated-pixi-tomls.gif)


_See the examples on the website! https://veckothegecko.github.io/annotated-pixi-tomls/examples/_

This uses the following Material for Mkdocs/Zensical features:

- Codeblock annotations ([Material for Mkdocs](https://squidfunk.github.io/mkdocs-material/setup/extensions/python-markdown-extensions/#snippets) |  [Zensical](https://zensical.org/docs/authoring/code-blocks/?h=annotation#code-annotations))
- Snippets ([Material for Mkdocs](https://squidfunk.github.io/mkdocs-material/setup/extensions/python-markdown-extensions/#snippets) | [Zensical](https://zensical.org/docs/setup/extensions/python-markdown-extensions/?h=snipp#snippets))


### usage


- Install this package `pixi add --pypi 'annotated-pixi-tomls@git+https://github.com/VeckoTheGecko/annotated-pixi-tomls'`
- Define your TOMLs and their outputs (see [./docs/pixi-tomls/generated-annotated/main.py](./docs/pixi-tomls/generated-annotated/main.py) for an example)
- Embed the outputs as snippets (see [./docs/examples.md](./docs/examples.md) for an example)
- Integrate (re)generation of the TOMLs into your `docs` Pixi task by adding it as a task dependency (see [./pyproject.toml](./docs/examples.md) for an example), and add the output folder to `.gitignore`.



### dev


```
pixi task list

```

PRs welcome. Adding cool examples are very welcome.

### Motivation

I was looking through the Pixi docs, and noticed there were a lot of times where a topic was being taught and the person writing the docs page wanted to show the pixi.toml modification and the CLI command required. I think that this doubling up gets a bit tiring for the person writing since people mostly either use the TOML or use the CLI. This doubling up also get's hard to maintain.

I build this website/tooling to make it easier to illustrate how Pixi comands change the pixi.toml. By defining commands to be run, the resulting TOML is shown with helpful annotations rendered within. This project can either exist as its own resource, or be integrated upstream into the original docs if deemed helpful.

