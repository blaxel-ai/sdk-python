# Changelog

## [0.4.37](https://github.com/blaxel-ai/sdk-python/compare/v0.4.36...v0.4.37) (2026-12-31)


### Features

* **workspace:** read the lockdown proxy mode ([#380](https://github.com/blaxel-ai/sdk-python/issues/380)) ([b022cef](https://github.com/blaxel-ai/sdk-python/commit/b022cef1cc038f04d53b34415a09bbae70c34801))


### Upgrade notes

* `lockdown` is the new name of the `off` workspace proxy mode. SDK versions before 0.4.37 raise `ValueError` when they read a workspace whose proxy mode is `lockdown`: upgrade before setting that mode.

## [0.4.36](https://github.com/blaxel-ai/sdk-python/compare/v0.4.35...v0.4.36) (2026-12-29)


### Features

* **proxy:** manage dedicated agent proxies ([#378](https://github.com/blaxel-ai/sdk-python/issues/378)) ([e47f958](https://github.com/blaxel-ai/sdk-python/commit/e47f9580c01eaa515aee62b096cc3edb56571b81))


### Upgrade notes

* The generated `get_sandbox`, `get_agent`, `get_function` and `get_job` no longer take a `show_secrets` keyword: the API no longer has that parameter. A caller that passes it now gets a `TypeError`.
* `egress_gateway` on a proxy is not supported yet: the API refuses a create that sets it.
* A new secret with an empty destination list may be used toward every host (it is stored as `["*"]`).

## [0.4.35](https://github.com/blaxel-ai/sdk-python/compare/v0.4.34...v0.4.35) (2026-12-18)


### Features

* **sandbox:** return whole process output past 64 KB and stream file reads ([#374](https://github.com/blaxel-ai/sdk-python/issues/374)) ([3cdcd1b](https://github.com/blaxel-ai/sdk-python/commit/3cdcd1ba887e155e67781b2b5af5f4de6393f740))


### Bug Fixes

* **core:** stop reporting transport failures as unhandled SDK exceptions (SDK-PYTHON-13Z) ([#350](https://github.com/blaxel-ai/sdk-python/issues/350)) ([9bc1739](https://github.com/blaxel-ai/sdk-python/commit/9bc17392b3b6866465ae35d518d76eb16021e7bd))
* **sentry:** don't report uncaught server HTTP responses as SDK exceptions ([#363](https://github.com/blaxel-ai/sdk-python/issues/363)) ([e02ee02](https://github.com/blaxel-ai/sdk-python/commit/e02ee027fc844b766e0374509d61dd53d96f2133))
* **sentry:** recover missing module name from message so optional-import errors stay filtered (Fixes SDK-PYTHON-C9) ([#360](https://github.com/blaxel-ai/sdk-python/issues/360)) ([ff7ff73](https://github.com/blaxel-ai/sdk-python/commit/ff7ff735f6224ec85e1c6246407af4d216883659))
* **sentry:** stop attributing user job errors to the SDK via the launcher frame ([#243](https://github.com/blaxel-ai/sdk-python/issues/243)) ([5b5005b](https://github.com/blaxel-ai/sdk-python/commit/5b5005ba393790de6a3147d03a1059a6c2e4ce11))
* **sentry:** stop reporting downstream provider HTTP errors as SDK bugs ([#254](https://github.com/blaxel-ai/sdk-python/issues/254)) ([9ce4103](https://github.com/blaxel-ai/sdk-python/commit/9ce4103b1a80c24194c55131695f356021d0abb0))
* **sentry:** stop reporting missing-credentials errors as SDK bugs (SDK-PYTHON-146) ([#366](https://github.com/blaxel-ai/sdk-python/issues/366)) ([e4a430a](https://github.com/blaxel-ai/sdk-python/commit/e4a430a2c7eebf9642ad273b4d4f37024d354c8b))
* **sentry:** stop reporting non-JSON upstream bodies as SDK exceptions ([#292](https://github.com/blaxel-ai/sdk-python/issues/292)) ([31ff9cc](https://github.com/blaxel-ai/sdk-python/commit/31ff9ccaf5ab9fa6c1a2eb2bb854de62854b4e3f))
