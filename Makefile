NAME = nmake
VERSION = $(NAME)
FINAL = $(VERSION)

install: clean ??linux
	echo 'Installing nMake...'

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .

clean: ??windows
	echo 'Cleaning...' 
	echo 'Cleaned'
	echo 'Success'

test: ??darwin ??linux # This may print "nmake" 3 times
	echo "$(NAME) $(VERSION) $(FINAL)"
