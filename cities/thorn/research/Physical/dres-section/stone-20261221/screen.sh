# Diagnostic substitution on a copy only. Never touch the original map catalogue.
set -eu
test ! -e "$3"
cp -R "$1" "$3"
for suffix in .png _n.png; do
 cp "$2/dresochre$suffix" "$3/ochre$suffix"
 cp "$2/dreslime$suffix" "$3/plaster$suffix"
done
