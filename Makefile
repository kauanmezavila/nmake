NAME = nmake
VERSION = 0.2.1

install:
	echo 'Installing nMake...'

clean:
	echo 'Cleaning...'
	ech 'Cleaned'
	echo 'Success'

test:
	echo "$(NAME) $(VERSION)"

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .