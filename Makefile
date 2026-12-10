NAME = nmake
VERSION = $(NAME)
FINAL = $(VERSION)

install: clean
	echo 'Installing nMake...'
	
compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .

clean:
	echo 'Cleaning...' 
	echo 'Cleaned'
	echo 'Success'

test:
	echo "$(NAME) $(VERSION) $(FINAL)"
