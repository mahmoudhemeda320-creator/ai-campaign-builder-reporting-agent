"""Meta read-only integration scaffold. No write/publish operations are implemented."""
import os

class MetaConfigurationError(RuntimeError):
    pass

class MetaReadOnlyClient:
    def __init__(self, access_token=None, ad_account_id=None, api_version=None):
        self.access_token = access_token
        self.ad_account_id = ad_account_id
        self.api_version = api_version

    @classmethod
    def from_env(cls):
        return cls(
            access_token=os.getenv("META_ACCESS_TOKEN"),
            ad_account_id=os.getenv("META_AD_ACCOUNT_ID"),
            api_version=os.getenv("META_API_VERSION", ""),
        )

    def configuration_status(self):
        configured = bool(self.access_token and self.ad_account_id and self.api_version)
        return {
            "configured": configured,
            "ad_account_id_present": bool(self.ad_account_id),
            "api_version_present": bool(self.api_version),
            "access_token_present": bool(self.access_token),
            "message": "Meta API credentials are not configured. CSV/XLSX reporting remains available."
            if not configured else "Credentials are present, but live API retrieval is not implemented in this MVP."
        }

    def get_campaign_insights(self, *args, **kwargs):
        raise NotImplementedError(
            "Live Meta Insights retrieval is not implemented. Add the official API adapter, token validation, "
            "permissions checks, paging, rate-limit handling, and tests before enabling."
        )
