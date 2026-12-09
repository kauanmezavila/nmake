NAME = nmake

install:
	echo 'Installing nMake...'

clean:
	echo 'Cleaning...'
	ech 'Cleaned'
	echo 'Success'

compile:
	pipx uninstall $(NAME) && pipx install -f . || pipx install -f .