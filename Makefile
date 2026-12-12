NAME = nmake

install:
	pipx install -f .

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .
