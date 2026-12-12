<div align="center">
  <h1>nMake</h1>
  <p>A newer and aesthetic Make command for modern development</p>
  <p><b>v0.4.3: The Makefile companion</b></p>
  <img src="imgs/banner.png">
</div>

# What it is

Bored of the classical Make?
Think that Make is not juicy?
Think that Make only works for C projects?

**nMake can solve it!**

The ideia is to "recreate" the Make program but with better and prettier "interface",
new features (like per command return status and resume), and a lot more!

Obvious it can't be EXACTLY like the Make command but with new features, whatever i will do my best.

# What it can do NOW

- Read, interpret and run Makefiles (the base things like target and recipe)
- Run commands on the default structure
- Buffered on stream output
- Breakpoint on failure
- Sequential returns
- "Pardon" dependencies fails
- Resume of what was runned
- Variables and recursive variables
- Time benchmarks and status
- Target depencies recursively (internal targets only)
- Support to comments
- **Commands alloweds only on certain OS's**
- Run commands by code (a command in code format so it can be shared)
- Lookup Makefiles

# What it WILL do

[Nothing for now]

# Install it

You NEED:

- Python >= 3.12
- Pipx (Don't have it? [Install Pipx](https://github.com/kauanmezavila/install/blob/main/pipx/README.md))
- Optionals:
  - Make
  - Git

## One command install

```bash
git clone https://github.com/kauanmezavila/nmake && cd nmake && make install || pipx install .
```

## Quick install

Install the code

- If you have git, clone the repo

  ```bash
  git clone https://github.com/kauanmezavila/nmake
  ```

- If you don't have git, install the source:

  [_Install the .zip_](https://github.com/kauanmezavila/nmake/archive/refs/heads/main.zip)

Go to the folder

```bash
cd nmake
```

Install the global command

- If you have Make

  ```bash
  make install
  ```

- If you don't have Make

  ```bash
  pipx install .
  ```

# nMake supported Makefile example

```makefile
NAME = nmake
VERSION = $(NAME)
FINAL = $(VERSION)

install: clean ??linux
	echo 'Installing nMake...'

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .

clean: test
	echo 'Cleaning...'
	echo 'Cleaned'
	echo 'Success'

test: ??darwin ??linux # This may print "nmake" 3 times
	echo "$(NAME) $(VERSION) $(FINAL)"
```
