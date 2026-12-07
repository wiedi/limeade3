FROM python:3.15
ENV PYTHONUNBUFFERED 1
RUN pip install --upgrade pip

RUN apt-get update && apt-get install -y \
    binutils \
    gettext

RUN mkdir -p /app/src
COPY req.txt /app/src/
RUN pip install -r /app/src/req.txt

WORKDIR /app/src

RUN ipython profile create && echo "c.TerminalInteractiveShell.display_completions = 'readlinelike'" >> /root/.ipython/profile_default/ipython_config.py

COPY . /app/src

ENTRYPOINT ["/app/src/entrypoint.sh"]
CMD ["gunicorn", "--config", "gunicorn_config.py", "limeade3.wsgi:application"]