#!/bin/bash
set -o errexit
set -o pipefail
set -o nounset

if [ ${RUN_MIGRATIONS:-no} = "yes" ]
then
	./manage.py collectstatic --noinput
	./manage.py migrate --noinput
fi

exec "$@"
