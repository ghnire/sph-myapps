import json

from plone.restapi.services import Service
from Products.CMFCore.utils import getToolByName
from AccessControl import getSecurityManager
from plone.registry.interfaces import IRegistry
from zope.component import getUtility
from sph_myapps.app_catalog import get_accessible_app_uids


class MyAppsPreferencesGet(Service):
    """Return My Apps preferences for the authenticated user."""

    def reply(self):
        membership = getToolByName(self.context, "portal_membership")

        if membership.isAnonymousUser():
            self.request.response.setStatus(401)
            return {
                "error": {
                    "type": "Unauthorized",
                    "message": "Authentication required.",
                }
            }

        member = membership.getAuthenticatedMember()
        stored = member.getProperty("my_apps_order", "")

        if not stored:
            registry = getUtility(IRegistry)
            default_stored = registry.get(
                "sph_myapps.default_app_uids", "[]"
            )

            try:
                default_uids = json.loads(default_stored)
            except (ValueError, TypeError):
                self.request.response.setStatus(500)
                return {
                    "error": {
                        "type": "InternalServerError",
                        "message": "Invalid default Apps configuration.",
                    }
                }

            if (
                not isinstance(default_uids, list)
                or any(not isinstance(uid, str) for uid in default_uids)
            ):
                self.request.response.setStatus(500)
                return {
                    "error": {
                        "type": "InternalServerError",
                        "message": "Invalid default Apps configuration.",
                    }
                }

            return {
                "configured": False,
                "app_uids": [],
                "effective_app_uids": get_accessible_app_uids(
                    self.context, default_uids
                ),
            }

        try:
            app_uids = json.loads(stored)
        except (ValueError, TypeError):
            self.request.response.setStatus(500)
            return {
                "error": {
                    "type": "InternalServerError",
                    "message": "Invalid stored My Apps preferences.",
                }
            }

        if (
            not isinstance(app_uids, list)
            or any(not isinstance(uid, str) for uid in app_uids)
        ):
            self.request.response.setStatus(500)
            return {
                "error": {
                    "type": "InternalServerError",
                    "message": "Invalid stored My Apps preferences.",
                }
            }

        return {
            "configured": True,
            "app_uids": app_uids,
            "effective_app_uids": get_accessible_app_uids(self.context, app_uids),
        }

class MyAppsPreferencesPatch(Service):
    """Update My Apps preferences for the authenticated user."""

    def reply(self):
        membership = getToolByName(self.context, "portal_membership")

        if membership.isAnonymousUser():
            return self._error(401, "Authentication required.")

        try:
            data = json.loads(self.request.get("BODY", "{}"))
        except (ValueError, TypeError):
            return self._error(400, "Invalid JSON request body.")

        if not isinstance(data, dict):
            return self._error(400, "Request body must be a JSON object.")

        if set(data) == {"reset"}:
            if data["reset"] is not True:
                return self._error(
                    400,
                    "reset must be true.",
                )

            member = membership.getAuthenticatedMember()

            member.setMemberProperties(
                {"my_apps_order": ""},
                force_empty=True,
            )

            return {
                "configured": False,
                "app_uids": [],
            }

        if set(data) != {"app_uids"}:
            return self._error(
                400,
                "Request must contain only app_uids.",
            )

        app_uids = data["app_uids"]

        if not isinstance(app_uids, list):
            return self._error(400, "app_uids must be an array.")

        if len(app_uids) > 50:
            return self._error(400, "Maximum 50 applications allowed.")

        if any(
            not isinstance(uid, str) or not uid.strip()
            for uid in app_uids
        ):
            return self._error(
                400,
                "Each application UID must be a nonempty string.",
            )

        if len(app_uids) != len(set(app_uids)):
            return self._error(
                400,
                "Duplicate application UIDs are not allowed.",
            )

        catalog = getToolByName(self.context, "portal_catalog")
        security_manager = getSecurityManager()

        for uid in app_uids:
            results = catalog(UID=uid, portal_type="app")

            if len(results) != 1:
                return self._error(
                    400,
                    "Unknown or unavailable application UID.",
                )

            app = results[0].getObject()

            if not security_manager.checkPermission("View", app):
                return self._error(
                    400,
                    "Unknown or unavailable application UID.",
                )

        member = membership.getAuthenticatedMember()

        member.setMemberProperties(
            {"my_apps_order": json.dumps(app_uids)},
            force_empty=True,
        )

        return {
            "configured": True,
            "app_uids": app_uids,
        }

    def _error(self, status, message):
        self.request.response.setStatus(status)
        return {
            "error": {
                "type": "BadRequest" if status == 400 else "Unauthorized",
                "message": message,
            }
        }