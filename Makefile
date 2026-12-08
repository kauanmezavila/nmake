install:
	echo 'Installing nMake...'

clean:
	echo 'Cleaning...'
	ech 'Cleaned'
	echo 'Success'

compile:
	pipx uninstall nmake && pipx install -f . || pipx install -f .