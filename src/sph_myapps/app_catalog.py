from AccessControl import getSecurityManager
from Products.CMFCore.utils import getToolByName


def get_accessible_app_uids(context, app_uids):
    """Return accessible App UIDs, preserving their original order."""

    catalog = getToolByName(context, "portal_catalog")
    security_manager = getSecurityManager()

    accessible = []

    for uid in app_uids:
        results = catalog(UID=uid, portal_type="app")

        if len(results) != 1:
            continue

        try:
            app = results[0].getObject()
        except (KeyError, AttributeError):
            continue

        if security_manager.checkPermission("View", app):
            accessible.append(uid)

    return accessible