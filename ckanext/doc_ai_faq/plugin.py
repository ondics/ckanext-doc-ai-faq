"""CKAN entry point. Only connects CKAN interfaces to the modules that do the work."""

from ckan import plugins
from ckan.lib.plugins import DefaultTranslation
from ckan.plugins import toolkit

from ckanext.doc_ai_faq.config import settings
from ckanext.doc_ai_faq.dataset import form, trigger
from ckanext.doc_ai_faq.web import admin, helpers


@toolkit.blanket.config_declarations  # reads config_declaration.yaml next to this file
class DocAiFaqPlugin(plugins.SingletonPlugin, DefaultTranslation):
    plugins.implements(plugins.IConfigurer)
    plugins.implements(plugins.IPackageController, inherit=True)
    plugins.implements(plugins.IBlueprint)
    plugins.implements(plugins.ITemplateHelpers)
    plugins.implements(plugins.IActions)
    plugins.implements(plugins.ITranslation)  # i18n/, domain ckanext-doc_ai_faq

    # IConfigurer: templates, css + which settings the admin tab may save

    def update_config(self, config_):
        toolkit.add_template_directory(config_, "templates")
        toolkit.add_resource("assets", "doc_ai_faq")
        toolkit.add_public_directory(config_, "public")

    def update_config_schema(self, schema):
        ignore_missing = toolkit.get_validator("ignore_missing")
        unicode_safe = toolkit.get_validator("unicode_safe")
        schema.update(
            {key: [ignore_missing, unicode_safe] for key in settings.SETTINGS}
        )
        return schema

    # IPackageController: resource changes also run through package_update

    def after_dataset_create(self, context, pkg_dict):
        trigger.on_dataset_change(context, pkg_dict)

    def after_dataset_update(self, context, pkg_dict):
        trigger.on_dataset_change(context, pkg_dict)

    # IBlueprint: admin tab

    def get_blueprint(self):
        return admin.get_blueprints()

    # IActions: the DOC-AI-FAQ box of the dataset form becomes extras

    def get_actions(self):
        return {"package_update": form.package_update}

    # ITemplateHelpers: dataset page and dataset form

    def get_helpers(self):
        return helpers.get_helpers()
