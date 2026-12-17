# CKAN Extension Document AI FAQ


CKAN extension that answers questions about a dataset's document
with an LLM and shows the answers as FAQ on the dataset page.

This extension brings AI power to CKAN document resources without risking AI costs to explode.

The dataset author lists the questions and picks a resource (PDF or text).
On every change of the dataset a background job reads the document,
sends it with the questions to an OpenAI-compatible chat completions
endpoint and stores the answers in the dataset.

Visitors see the answers as collapsible FAQ above "Additional Info".
Editors also see why a run failed, e.g. when the document is too
large for the model.

Tested with: CKAN 2.11

Published on

* Github: https://github.com/ondics/ckanext-doc-ai-faq

## Requirements

* CKAN 2.11
* A running CKAN background worker (`ckan jobs worker`), see below.
  Without a worker no FAQ is generated.
* An OpenAI-compatible chat completions endpoint
  (OpenAI, Mistral, Ollama, vLLM, LiteLLM, ...) and a token

### AI Configuration in User interface 

The system administrator configures 
* the Ai endpoint
* the AI token
* AI model and
* the system prompt / harness

No additional ENV-variable, no .ini settings are required.

<img src="./docs/Config.png" alt="Alt Text" style="width:75%; height:auto;">

### Questions and answers for the end users

The data author selects a document resource and creates questions - one question a line.

<img src="./docs/Questions.png" alt="Alt Text" style="width:50%; height:auto;">

## Installation

### Source Installation

Extract the ZIP file containing ckanext-doc-ai-faq e.g.:

    unzip ckanext-doc-ai-faq.zip -d /usr/lib/ckan/default/src

Activate your CKAN virtual environment:

    . /usr/lib/ckan/default/bin/activate

Install extension inside the virtual environment:

    cd ckanext-doc-ai-faq
    pip install .

Make sure to add the plugin to ckan.plugins in your config file, located
in `/etc/ckan/default/ckan.ini` by default (before `envvars`, if used):

    ckan.plugins = ... doc_ai_faq ...

Restart CKAN and the worker:

    supervisorctl restart ckan-uwsgi: ckan-worker:

### Installation using Docker

Download and extract the ZIP file containing ckanext-doc-ai-faq
in `./ckan-extensions` e.g.:

    unzip ckanext-doc-ai-faq.zip

Copy and install via `Dockerfile`:

    COPY ckan-extensions/ $SRC_DIR
    RUN cd $SRC_DIR/ckanext-doc-ai-faq && \
        pip3 install -r requirements.txt && \
        python3 setup.py develop

Add the plugin to `CKAN__PLUGINS` in your .env file:

    CKAN__PLUGINS = ... doc_ai_faq ...

Restart CKAN and worker containers:

    docker restart ckan ckan-worker

## Background Worker

The LLM call can take minutes, so it never runs inside a web request.
The extension uses CKAN's standard background jobs (Redis queue, which
CKAN already needs). A worker process must run next to CKAN, the same
as for ckanext-xloader or ckanext-harvest.

If no worker runs, the dataset page keeps showing
"FAQ wird gerade erzeugt" and no FAQ appears.

### Worker with supervisor (source installation)

CKAN ships an example config in `ckan/config/supervisor-ckan-worker.conf`.
A minimal version, e.g. in `/etc/supervisor/conf.d/ckan-worker.conf`:

    [program:ckan-worker]
    command=/usr/lib/ckan/default/bin/ckan -c /etc/ckan/default/ckan.ini jobs worker
    user=ckan
    autostart=true
    autorestart=true
    stopwaitsecs=600

Load it:

    supervisorctl reread
    supervisorctl update

### Worker with Docker

Run a second container from the same CKAN image with the same
environment and storage volume, but with the worker as command.
Example for `docker-compose.yml`:

    ckan-worker:
      image: <your ckan image>
      env_file:
        - .env
      command: ["ckan", "-c", "/srv/app/ckan.ini", "jobs", "worker"]
      depends_on:
        ckan:
          condition: service_healthy
      volumes:
        - ckan_storage:/var/lib/ckan
      restart: unless-stopped

The worker needs the storage volume to read uploaded documents.

### Check the worker

    ckan -c /etc/ckan/default/ckan.ini jobs list

Jobs that stay in the list are not processed, so no worker runs.
The worker does not reload code: restart it after updating the extension.

## Configuration

As sysadmin open `/ckan-admin`, tab **DOC-AI-FAQ** in the browser:

**AI-Endpunkt**: Full URL, e.g. `https://api.openai.com/v1/chat/completions`

**AI-Token**: Sent as `Authorization: Bearer <token>`.
Leave the field empty to keep the stored token.

**AI-Modell**: Model name, e.g. `gpt-4o-mini`

**FAQ-Prompt**: System prompt. A JSON format instruction, the document
text and the questions are appended automatically.
An empty field means the built-in default prompt. The field shows it as a
placeholder in the language of the admin page, but the worker picks the
German or English version by `ckan.locale_default`. Any other site language
gets the English one.

**Save and test connection** saves the form and sends a short test message
with the saved endpoint, token and model. The page then shows whether the
model answered, or the reason it did not (address unreachable, wrong token,
unknown model, ...). The test makes one small AI request.

The values are stored in the `system_info` table. The worker reads them
for every job, no restart needed. Defaults may also be set in `ckan.ini`:

    ckanext.doc_ai_faq.endpoint = https://api.openai.com/v1/chat/completions
    ckanext.doc_ai_faq.token = ...
    ckanext.doc_ai_faq.model = gpt-4o-mini

## Usage

Edit a dataset that has a PDF or text resource. Below the custom fields
is the DOC-AI-FAQ box:

1. Click **Set up FAQ**, choose the document and enter the questions,
   one per line.
2. Save the dataset. The background job asks the AI and stores the answers.

When you edit the dataset again, the document is locked. Pick a question
in the dropdown to change its wording or its answer, delete it, or add a
new one. Saving calls the AI again only if "Ask the AI again when saving"
is ticked or a question has no answer, e.g. a new one. All other answers
stay as you edited them.

To use a different document, tick "Remove the FAQ with all questions and
answers", save, and set up the FAQ again.

### Dataset extras

The box stores everything in dataset extras. The dataset form and the
"Additional Info" table hide them, API clients can still use them:

**doc-ai-questions**: The questions. Each question starts with `*` at the
beginning of a line. Following lines belong to the question before.

    * What is the document about?
    * Who is the publisher?

**doc-ai-resource**: ID or name of a resource of **this** dataset
(PDF or plain text).

**doc_ai_faq_skip** (optional): Any value, e.g. `true`, stops the AI run
for this dataset. `false`, `0`, `no`, `nein` or empty switch it on again.

The job starts when a dataset with questions is saved and has no answers
yet. The answers are stored in the extra `doc-ai-faq`. Delete that extra
to run the AI again through the API. If the run fails, editors see the
reason on the dataset page (stored in the extra `doc-ai-error`).

## Extension architecture

![doc-ai-faq](./docs/ckanext-document-ai-faq.png)

## Known Limitations

* Uploading a new version of the document does not update existing
  answers. Tick "Ask the AI again when saving" afterwards.
* The DOC-AI-FAQ box is in the edit form only. A new dataset has no
  resources yet, so set up the FAQ after adding the document.
* Large documents are not shortened. If they exceed the context window
  of the model, the job fails and editors see a hint.
* Uploads are read from local filesystem storage only (no S3 etc.).
* Scanned PDFs without text layer, DOCX, XLSX etc. are not supported.
* Link resources are downloaded by the worker (like datapusher/xloader).
  Editors could enter internal URLs whose content then ends up in the FAQ.

## Translations

Source texts are English, a German translation is included.
CKAN picks the language from the URL, e.g. `/de/dataset/...`.

Files are in `ckanext/doc_ai_faq/i18n/`, gettext domain `ckanext-doc_ai_faq`.
Run these commands in the extension directory, inside the CKAN
environment (needs CKAN's `ckan` extractor for templates):

Update the template after changing texts:

    pybabel extract -F babel.cfg --no-location -o ckanext/doc_ai_faq/i18n/ckanext-doc_ai_faq.pot ckanext

Update the German catalog, then translate the new entries in the `.po` file:

    pybabel update -D ckanext-doc_ai_faq -i ckanext/doc_ai_faq/i18n/ckanext-doc_ai_faq.pot -d ckanext/doc_ai_faq/i18n -l de

Add a new language, e.g. French:

    pybabel init -D ckanext-doc_ai_faq -i ckanext/doc_ai_faq/i18n/ckanext-doc_ai_faq.pot -d ckanext/doc_ai_faq/i18n -l fr

Compile and restart CKAN:

    pybabel compile -D ckanext-doc_ai_faq -d ckanext/doc_ai_faq/i18n --statistics

## Development with ckan-docker

`docker-compose.dev.yml` contains the service `ckan-worker`.
It does not reload code changes:

    docker compose -f docker-compose.dev.yml restart ckan-worker

## License

Released under the GNU Affero General Public License v3.0 or later.

See the file LICENSE for details.

## Author

(C) 2026, Ondics GmbH
