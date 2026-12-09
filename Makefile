NAME = nmake
VERSION = $(NAME)
FINAL = $(VERSION)

install: test clean
	echo 'Installing nMake...'

clean:
	echo 'Cleaning...' 
	echo 'Cleaned'
	echo 'Success'

test:
	echo "$(NAME) $(VERSION) $(FINAL)"

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .