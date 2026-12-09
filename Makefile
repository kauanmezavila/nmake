NAME = nmake
VERSION = 0.2.3

install: test clean
	echo 'Installing nMake...'

clean:
	echo 'Cleaning...'
	echo 'Cleaned'
	echo 'Success'

test:
	echo "$(NAME) $(VERSION)"

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .