# Annotated Pixi examples

I was looking through the Pixi docs, and noticed there were a lot of times where a topic was being taught and the person writing the docs page wanted to show the `pixi.toml` modification _and_ the CLI command required.
I think that this doubling up gets a bit tiring for the person writing since people mostly either use the TOML or use the CLI.
This doubling up also get's hard to maintain.

I build this website/tooling to make it easier to illustrate how Pixi comands change the `pixi.toml`.
By defining commands to be run, the resulting TOML is shown with helpful annotations rendered within.
This project can either exist as its own resource, or be integrated upstream into the original docs if deemed helpful.

See the [Examples](./examples.md)! 


Contributing to this project:

- Updating/adding to the Examples - send a PR!
- Suggesting edits to the script - open an issue