"""Cloudflare Workers AI implementation (FLUX.2 models, multipart input)."""

import base64
import binascii
import io
import logging

import httpx
from django.conf import settings
from PIL import Image, UnidentifiedImageError

from images.exceptions import (
    GenerationError,
    ProviderAuthError,
    ProviderQuotaExhausted,
    ProviderRateLimited,
    ProviderRejectedPrompt,
    ProviderTimeout,
    ProviderUnavailable,
)

from .base import GeneratedAsset, GenerationRequest, ImageProvider

logger = logging.getLogger("chitra.provider.cloudflare")

API_ROOT = "https://api.cloudflare.com/client/v4/accounts"

# Workers AI answers 429 both for "slow down" and for "today's free allocation
# is gone"; only this error code tells them apart.
DAILY_ALLOCATION_USED = 3036


class CloudflareProvider(ImageProvider):
    name = "cloudflare"

    def __init__(self, token=None, account_id=None, model=None, timeout=None):
        self.token = token if token is not None else settings.CF_API_TOKEN
        self.account_id = (
            account_id if account_id is not None else settings.CF_ACCOUNT_ID
        )
        self.model = model or settings.CF_MODEL
        self.timeout = timeout or settings.CF_TIMEOUT
        if not self.token or not self.account_id:
            raise ProviderAuthError("CF_API_TOKEN or CF_ACCOUNT_ID is not set")

    def describe(self):
        return {"provider": self.name, "model": self.model}

    def generate(self, request: GenerationRequest) -> GeneratedAsset:
        # `request.quality` is unused: FLUX.2 klein is distilled to a fixed
        # number of steps, so there is no sampler setting to map it onto.
        # A (None, value) tuple makes httpx send a plain multipart form field.
        fields = {
            "prompt": (None, request.prompt),
            "width": (None, str(request.width)),
            "height": (None, str(request.height)),
        }
        try:
            response = httpx.post(
                f"{API_ROOT}/{self.account_id}/ai/run/{self.model}",
                headers={"Authorization": f"Bearer {self.token}"},
                files=fields,
                timeout=self.timeout,
            )
        except httpx.TimeoutException as exc:
            logger.warning("Cloudflare timed out after %ss", self.timeout)
            raise ProviderTimeout(str(exc)) from exc
        except httpx.HTTPError as exc:
            logger.error("Could not reach Cloudflare: %s", exc.__class__.__name__)
            raise ProviderUnavailable(str(exc)) from exc

        if not response.is_success:
            raise self._translate_error(response)

        try:
            image_bytes = base64.b64decode(response.json()["result"]["image"])
            with Image.open(io.BytesIO(image_bytes)) as image:
                width, height = image.size
                content_type = Image.MIME[image.format]
        except (
            KeyError, TypeError, ValueError, binascii.Error, UnidentifiedImageError,
        ) as exc:
            logger.error("Cloudflare returned no readable image")
            raise GenerationError("Unreadable provider response") from exc

        return GeneratedAsset(
            image_bytes=image_bytes,
            content_type=content_type,
            provider=self.name,
            model=self.model,
            width=width,
            height=height,
        )

    def _translate_error(self, response):
        status = response.status_code
        try:
            codes = [error["code"] for error in response.json()["errors"]]
        except (KeyError, TypeError, ValueError):
            codes = []
        # Status and numeric codes are safe to log; the message text may echo
        # the prompt, so it is never logged or returned.
        logger.error("Cloudflare HTTP %s codes=%s model=%s", status, codes, self.model)
        detail = f"HTTP {status}"
        if DAILY_ALLOCATION_USED in codes:
            return ProviderQuotaExhausted(detail)
        if status in (401, 403, 404):
            return ProviderAuthError(detail)
        if status == 429:
            return ProviderRateLimited(detail)
        if status in (408, 504):
            return ProviderTimeout(detail)
        if status in (400, 422):
            return ProviderRejectedPrompt(detail)
        if status >= 500:
            return ProviderUnavailable(detail)
        return GenerationError(detail)
