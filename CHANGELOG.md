## [2.0.0-dev.32](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.31...v2.0.0-dev.32) (2026-12-25)

### Dependencies

* **deps:** bump ChimpBrowser to 0.1.2 ([b465fc8](https://github.com/IMXEren/prowl/commit/b465fc81e206dd928acb55a3463524db85bd8826))

## [2.0.0-dev.31](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.30...v2.0.0-dev.31) (2026-12-24)

### Bug Fixes

* **service:** cancel fetches whose caller disconnected ([c512485](https://github.com/IMXEren/prowl/commit/c51248567a77ed103d669484ee1ead00589c6b37))

### New Features

* **engines:** ChimpBrowser engine ([aac997f](https://github.com/IMXEren/prowl/commit/aac997f6373c19af7ccf71a42047f665e6291de0))
* **engines:** default to ChimpBrowser ([eddac6f](https://github.com/IMXEren/prowl/commit/eddac6f562320192049688223dd7df59896d6455))

## [2.0.0-dev.30](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.29...v2.0.0-dev.30) (2026-12-23)

### Bug Fixes

* **browser:** retry Cloudflare challenges for the whole fetch ([3d2f485](https://github.com/IMXEren/prowl/commit/3d2f485d2b7bfec8a692c5da3affb3b13f4da5e6))
* **captcha:** solve full-page challenges natively on reserved tabs ([ac1c407](https://github.com/IMXEren/prowl/commit/ac1c4079cd67ffef0b6cd176b0d9a25fa279e0b9))

### New Features

* **service:** report unresolved challenges and Cloudflare blocks ([e89418f](https://github.com/IMXEren/prowl/commit/e89418ff55ed93a71951ed715349eff6cba9a26b))

## [2.0.0-dev.29](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.28...v2.0.0-dev.29) (2026-12-22)

### New Features

* **service:** close the main browser when it is idle ([b7216d5](https://github.com/IMXEren/prowl/commit/b7216d5658b7893f12c300d5ccbec6ba565b92da))

## [2.0.0-dev.28](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.27...v2.0.0-dev.28) (2026-12-22)

### Bug Fixes

* **browser:** accept cookies for tabs in the shared profile ([96917d5](https://github.com/IMXEren/prowl/commit/96917d58f3cf62002cdac22475f44cadcb090fa3))

## [2.0.0-dev.27](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.26...v2.0.0-dev.27) (2026-12-22)

### Bug Fixes

* **browser:** stop waiting for pages that are down or unreachable ([cd40d77](https://github.com/IMXEren/prowl/commit/cd40d776ee56f76e22effba9bb69b4da48fbf75e))

### New Features

* **service:** open interactive tabs without waiting for the page ([20f3119](https://github.com/IMXEren/prowl/commit/20f31194ce4e53fdf64d71ebeb1ffa23fd112b21))

## [2.0.0-dev.26](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.25...v2.0.0-dev.26) (2026-12-21)

### Bug Fixes

* **docker:** install libatomic for the Playwright driver ([55e3b7d](https://github.com/IMXEren/prowl/commit/55e3b7dc70302037e27b5fc9bb524d01ce7570f3))

### Dependencies

* **deps:** bump clearcote to 0.78.0 ([556429f](https://github.com/IMXEren/prowl/commit/556429fa0b1ae6457e2f7c1cce8065f7b4ec14b4))
* **deps:** bump CloakBrowser to 0.8.1 ([6757aa5](https://github.com/IMXEren/prowl/commit/6757aa55f89829bda89490aa21527ee5a9ad991b))
* **deps:** bump curl-cffi to 0.17.1 ([de3e7f1](https://github.com/IMXEren/prowl/commit/de3e7f14ec575982dd364c63c0137a869c73ba44))
* **deps:** bump ruff to 0.17.8 ([cdecfb4](https://github.com/IMXEren/prowl/commit/cdecfb4f38b18dc2f90b737f2d0fea1aa8a0872b))
* **deps:** bump the Docker uv image to 0.14.0 ([00c2a0c](https://github.com/IMXEren/prowl/commit/00c2a0c5c17081490a42c3d79f825752669e9465))
* **deps:** bump turbohtml to 1.17.5 ([813d0d8](https://github.com/IMXEren/prowl/commit/813d0d837e92d6cde82d97b985a8189e4e369b85))

## [2.0.0-dev.25](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.24...v2.0.0-dev.25) (2026-12-21)

### Dependencies

* **deps:** lock playwright at 1.65.3 ([f0dd233](https://github.com/IMXEren/prowl/commit/f0dd2335c97a577cbafa217384a62137f0c80191))

## [2.0.0-dev.24](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.23...v2.0.0-dev.24) (2026-12-21)

### Dependencies

* **deps:** bump pycryptodome from 4.6.0 to 4.8.0 ([5ccb66e](https://github.com/IMXEren/prowl/commit/5ccb66e9fd5259794103b9b6c4a188e35824bcd1))

## [2.0.0-dev.23](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.22...v2.0.0-dev.23) (2026-12-21)

### Dependencies

* **deps:** bump cryptography from 50.0.2 to 51.0.1 ([6c6f7d3](https://github.com/IMXEren/prowl/commit/6c6f7d3afb78a8843aecb2cc0320677165ecbeb1))

## [2.0.0-dev.22](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.21...v2.0.0-dev.22) (2026-12-21)

### Dependencies

* **deps:** bump loguru from 0.7.3 to 0.8.0 ([aa8dd5f](https://github.com/IMXEren/prowl/commit/aa8dd5f117fb14eacb6e333f0151207ccc031a0d))

## [2.0.0-dev.21](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.20...v2.0.0-dev.21) (2026-12-21)

### Dependencies

* **deps:** bump pytest from 9.1.1 to 9.2.0 ([8f1e345](https://github.com/IMXEren/prowl/commit/8f1e345033831123ac7f40563936099d577f9663))

## [2.0.0-dev.20](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.19...v2.0.0-dev.20) (2026-12-01)

### Dependencies

* **deps:** bump pycryptodome from 4.2.0 to 4.6.0 ([69b143d](https://github.com/IMXEren/prowl/commit/69b143d9df32e336b906e2743dab321039996d4c))

## [2.0.0-dev.19](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.18...v2.0.0-dev.19) (2026-12-01)

### Dependencies

* **deps:** bump turbohtml from 1.15.3 to 1.16.5 ([2ce0d53](https://github.com/IMXEren/prowl/commit/2ce0d535e8f5f6a78f2528f4c6b64254621a1f0c))

## [2.0.0-dev.18](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.17...v2.0.0-dev.18) (2026-12-01)

### Dependencies

* **deps:** bump ruff from 0.17.1 to 0.17.6 ([50f64f6](https://github.com/IMXEren/prowl/commit/50f64f65134ff30b787c24de64da9abe130a77a4))

## [2.0.0-dev.17](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.16...v2.0.0-dev.17) (2026-12-01)

### Refactoring

* **service:** combine the isolated session refresh condition ([e2efe43](https://github.com/IMXEren/prowl/commit/e2efe4392bccd7486bce7c779a0728ef5120e1f7))

## [2.0.0-dev.16](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.15...v2.0.0-dev.16) (2026-12-01)

### New Features

* **browser:** select the browser engine through optional extras ([2218d17](https://github.com/IMXEren/prowl/commit/2218d173f5e467a7258bf5d03a97031ae28cac72))

## [2.0.0-dev.15](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.14...v2.0.0-dev.15) (2026-11-23)

### Bug Fixes

* **captcha:** retry mounted challenges on reserved tabs ([93af14d](https://github.com/IMXEren/prowl/commit/93af14d7f13666a4b744a9549e19817848bc039c))

### New Features

* **cdp:** expose authenticated browser and page sockets ([88ca02f](https://github.com/IMXEren/prowl/commit/88ca02fa8a3d9fc38d0816cf1fca742490607dfe))

### Dependencies

* **deps:** bump pydoll to 3.1.0-dev.1 ([c3e533e](https://github.com/IMXEren/prowl/commit/c3e533e125eae9e0a7a35fcb5659423dd8c8f82a))

## [2.0.0-dev.14](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.13...v2.0.0-dev.14) (2026-11-12)

### Bug Fixes

* **deps:** cap Playwright for CloakBrowser compatibility ([45c54df](https://github.com/IMXEren/prowl/commit/45c54df8a3758ffe66658dafe720f9c118921b2d))
* **docker:** install dependencies from uv lockfile ([ff65cd7](https://github.com/IMXEren/prowl/commit/ff65cd7a67599dccba62f22d735d120581797e7a))

### Dependencies

* **deps:** enable Docker image updates ([4bf04b6](https://github.com/IMXEren/prowl/commit/4bf04b6e4bce982d0fbe55dd5b52dffdd7ee2b7c))

## [2.0.0-dev.13](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.12...v2.0.0-dev.13) (2026-10-30)

### New Features

* **egress:** add context-bound proxy and storage state ([7d01a9b](https://github.com/IMXEren/prowl/commit/7d01a9b9bd1fe808aa249af402f578828de00e63))
* **egress:** read named contexts from mounted secret ([1793f68](https://github.com/IMXEren/prowl/commit/1793f6828379d96b13a5dbf29eea97d107fd8261))

## [2.0.0-dev.12](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.11...v2.0.0-dev.12) (2026-10-29)

### Dependencies

* **deps:** bump aiohttp to 3.14.5 ([d477d6b](https://github.com/IMXEren/prowl/commit/d477d6b59d761a62ef57b8c381f5d71ea53a37f4))
* **deps:** bump cloakbrowser to 0.6.4 ([3a23a44](https://github.com/IMXEren/prowl/commit/3a23a4447c171a4cac8d0ce4e5a4600c662d8799))
* **deps:** bump curl-cffi to 0.17.0 ([8320ec4](https://github.com/IMXEren/prowl/commit/8320ec4976f840330b3bc7b8472b72eb30f8ce7e))
* **deps:** bump pydoll-python to 3.0.1 ([d6565c6](https://github.com/IMXEren/prowl/commit/d6565c640d592678e9277b04c5cde8d58b3cb67d))

## [2.0.0-dev.11](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.10...v2.0.0-dev.11) (2026-10-29)

### Dependencies

* **deps:** bump pycryptodome from 4.0.1 to 4.2.0 ([#11](https://github.com/IMXEren/prowl/issues/11)) ([5e68222](https://github.com/IMXEren/prowl/commit/5e682226fb93e69f131fbcd2959c008abe5a0b12))

## [2.0.0-dev.10](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.9...v2.0.0-dev.10) (2026-10-29)

### Dependencies

* **deps:** bump turbohtml from 1.15.2 to 1.15.3 ([#10](https://github.com/IMXEren/prowl/issues/10)) ([e4ade9b](https://github.com/IMXEren/prowl/commit/e4ade9b67b349bf956e3368607c839bec5f8890a))

## [2.0.0-dev.9](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.8...v2.0.0-dev.9) (2026-10-29)

### Bug Fixes

* **browser:** migrate challenge handling to PyDoll 3 ([82fff0f](https://github.com/IMXEren/prowl/commit/82fff0f1bf4c6f3e5da65bcef83103b2fe8e0bfa))

## [2.0.0-dev.8](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.7...v2.0.0-dev.8) (2026-10-28)

### New Features

* **captcha:** solve challenges on reserved CDP tabs ([b98edbf](https://github.com/IMXEren/prowl/commit/b98edbf6378c94dc8b32294e552aa540d80aca79))

## [2.0.0-dev.7](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.6...v2.0.0-dev.7) (2026-10-22)

### Bug Fixes

* **captcha:** wait for stable GeeTest v4 layout ([05609e6](https://github.com/IMXEren/prowl/commit/05609e669861135dc0e5df82594ab7529e9279e8))

### New Features

* **service:** expose authenticated CDP reservation tunnel ([fd9e439](https://github.com/IMXEren/prowl/commit/fd9e439b045d4d6693040614fd21cbf389d7ee01))
* **service:** reserve browser tabs with protected lifecycle ([43296a2](https://github.com/IMXEren/prowl/commit/43296a2e919b264cb160a288d974834041189e47))

## [2.0.0-dev.6](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.5...v2.0.0-dev.6) (2026-10-18)

### Bug Fixes

* **captcha:** recognize Friendly Captcha agent frames ([4986750](https://github.com/IMXEren/prowl/commit/4986750372d881b20db9fa74468ba7f2fbb0332b))

### New Features

* **captcha:** add opt-in visual challenge adapters ([8caace8](https://github.com/IMXEren/prowl/commit/8caace85b2da846c7aba35b59b5d6d534650eab5))

### Dependencies

* **deps:** bump Pillow to 13.0.0 ([e947492](https://github.com/IMXEren/prowl/commit/e947492c8e4ba047b513f81c5e8c9716d73caa56))
* **deps:** bump pycryptodome to 4.0.1 ([9afc7a3](https://github.com/IMXEren/prowl/commit/9afc7a3f2d020d17eca2a0316945f8e6a1f351c5))
* **deps:** bump ruff to 0.17.1 ([6291344](https://github.com/IMXEren/prowl/commit/62913448d0fb38fa4ef4ae0d9da3b24edf745d00))
* **deps:** bump turbohtml to 1.15.2 ([8f6d80d](https://github.com/IMXEren/prowl/commit/8f6d80de6c373a4fb4722dae1169cbb43dface2a))

## [2.0.0-dev.5](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.4...v2.0.0-dev.5) (2026-10-14)

### Dependencies

* **deps:** bump cloakbrowser to 0.6.3 ([fe3fe47](https://github.com/IMXEren/prowl/commit/fe3fe47ae77d4a3b0830f7a0fa1f2df7ad2b1d20))
* **deps:** bump cryptography to 50.0.2 ([9ed8180](https://github.com/IMXEren/prowl/commit/9ed8180ddb13758487f05441733ca38f26737051))
* **deps:** bump curl_cffi to 0.16.3 ([f5815b2](https://github.com/IMXEren/prowl/commit/f5815b260cfeba2d8fce6167cc0b825008bc2618))
* **deps:** bump pycryptodome to 4.0.0 ([a053b66](https://github.com/IMXEren/prowl/commit/a053b663aa055149515863a5b875421f9b50d11f))
* **deps:** bump ruff to 0.17.0 ([920c5c4](https://github.com/IMXEren/prowl/commit/920c5c4386fe9006461c9a8c3d2c2e8e8f1c8b27))
* **deps:** bump transitive npm to 11.21.0 ([d4520ce](https://github.com/IMXEren/prowl/commit/d4520ceebd4ad773ece52b6637be4ff84e0c7dd2))
* **deps:** bump turbohtml to 1.15.1 ([b6d973f](https://github.com/IMXEren/prowl/commit/b6d973f4721442a5eb1e0ab124ce7bce79e13faa))
* **deps:** update transitive handlebars ([3153e8b](https://github.com/IMXEren/prowl/commit/3153e8bc74479d72d2b679f5d79829f718d446d5))

## [2.0.0-dev.4](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.3...v2.0.0-dev.4) (2026-10-14)

### ⚠ BREAKING CHANGES

* **routing:** Fetch requests without mode now use auto routing instead of browser-only execution. Set mode to browser to retain JavaScript rendering on every fetch.

### New Features

* **routing:** default fetch execution mode to auto ([6ceec3d](https://github.com/IMXEren/prowl/commit/6ceec3d80322c2778d513a9f87d78143c51dca7d))

## [2.0.0-dev.3](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.2...v2.0.0-dev.3) (2026-10-14)

### Bug Fixes

* **typing:** use generator annotations for context managers ([f305bc8](https://github.com/IMXEren/prowl/commit/f305bc864312c6d97c35210a05a8cf9c900d9ee8))

### Refactoring

* replace direct requests helper dependencies ([fafdf0d](https://github.com/IMXEren/prowl/commit/fafdf0d464fdf08a0792a49ae63e19d6dad4a8b5))
* **structures:** relocate and clean up RWLock ([d2e6abf](https://github.com/IMXEren/prowl/commit/d2e6abfdf4bac4bdab4dcfa9ae39fa79734d6fcd))

## [2.0.0-dev.2](https://github.com/IMXEren/prowl/compare/v2.0.0-dev.1...v2.0.0-dev.2) (2026-10-14)

### ⚠ BREAKING CHANGES

* **captcha:** remove tabs_till_verify and turnstile_token. Use solveCaptcha (solve_captcha in Python) and captcha_provider/captcha_token instead.

### New Features

* **captcha:** unify widget solving behind solveCaptcha ([4b4c595](https://github.com/IMXEren/prowl/commit/4b4c595cce6bb6eb3eec2b315a9c33a25000184a))

## [2.0.0-dev.1](https://github.com/IMXEren/prowl/compare/v1.2.0-dev.1...v2.0.0-dev.1) (2026-10-09)

### ⚠ BREAKING CHANGES

* **service:** PageHandler and PageResponse replace the Site and Source Python exports. The old browser.site and browser.egress import paths were removed.

### New Features

* **browser:** add isolated contexts, page handling, and challenge solvers ([56f425b](https://github.com/IMXEren/prowl/commit/56f425b80413ad80327be596f544eec8e5787079))
* **proxy:** add authenticated bridge and forward-proxy primitives ([ace9d95](https://github.com/IMXEren/prowl/commit/ace9d956f89d6ab30498891701e4849e696a03ce))
* **service:** add session-aware routing, persistence, and metrics ([9df9e30](https://github.com/IMXEren/prowl/commit/9df9e30337e6e4a2a57f803890c13bde2e5b6971))

## [1.2.0-dev.1](https://github.com/IMXEren/prowl/compare/v1.1.0...v1.2.0-dev.1) (2026-09-26)

### New Features

* **browser:** isolate named egresses and configure launches ([bfb83d5](https://github.com/IMXEren/prowl/commit/bfb83d58b81791ca3992b79f1b83b9da138a3a7b))
* **service:** support named egresses and interactive browser sessions ([886c203](https://github.com/IMXEren/prowl/commit/886c203e40f6685b8aa3946708f26e1f168ab3d4))

## [1.1.0](https://github.com/IMXEren/prowl/compare/v1.0.0...v1.1.0) (2026-09-23)

### Bug Fixes

* **browser:** isolate custom request headers ([681eadb](https://github.com/IMXEren/prowl/commit/681eadb195314236cb4268cdc1f926cf840fbe88))
* **release:** keep platform manifests a retained image needs ([e98bf35](https://github.com/IMXEren/prowl/commit/e98bf35bf9ef3bde315026c1f9738919f075214c))
* **release:** make the arm64 merge run and push by digest ([f30d258](https://github.com/IMXEren/prowl/commit/f30d258872caa1e0e02a1525821d12459420f3a9))
* **release:** publish the image with a personal access token ([975c118](https://github.com/IMXEren/prowl/commit/975c1186aa347fed1f8db45c2f2ead0498bb3a7e))
* **service:** validate and scope browser headers ([ef553d7](https://github.com/IMXEren/prowl/commit/ef553d7560d78c02240e63290810d48a76344d82))

### New Features

* **release:** publish a native arm64 image ([933bd88](https://github.com/IMXEren/prowl/commit/933bd883aa12b656f6fdf945ad6bf9ae6413747a))
* **release:** publish the private GHCR image ([c161259](https://github.com/IMXEren/prowl/commit/c161259650ca89a09959f401faf5151a86de4781))

## [1.1.0-dev.2](https://github.com/IMXEren/prowl/compare/v1.1.0-dev.1...v1.1.0-dev.2) (2026-09-23)

### Bug Fixes

* **release:** publish the image with a personal access token ([975c118](https://github.com/IMXEren/prowl/commit/975c1186aa347fed1f8db45c2f2ead0498bb3a7e))

## [1.1.0-dev.1](https://github.com/IMXEren/prowl/compare/v1.0.1-dev.1...v1.1.0-dev.1) (2026-09-23)

### Bug Fixes

* **release:** keep platform manifests a retained image needs ([e98bf35](https://github.com/IMXEren/prowl/commit/e98bf35bf9ef3bde315026c1f9738919f075214c))
* **release:** make the arm64 merge run and push by digest ([f30d258](https://github.com/IMXEren/prowl/commit/f30d258872caa1e0e02a1525821d12459420f3a9))

### New Features

* **release:** publish a native arm64 image ([933bd88](https://github.com/IMXEren/prowl/commit/933bd883aa12b656f6fdf945ad6bf9ae6413747a))
* **release:** publish the private GHCR image ([c161259](https://github.com/IMXEren/prowl/commit/c161259650ca89a09959f401faf5151a86de4781))

## [1.0.1-dev.1](https://github.com/IMXEren/prowl/compare/v1.0.0...v1.0.1-dev.1) (2026-09-22)

### Bug Fixes

* **browser:** isolate custom request headers ([681eadb](https://github.com/IMXEren/prowl/commit/681eadb195314236cb4268cdc1f926cf840fbe88))
* **service:** validate and scope browser headers ([ef553d7](https://github.com/IMXEren/prowl/commit/ef553d7560d78c02240e63290810d48a76344d82))

## 1.0.0 (2026-09-22)

### Bug Fixes

* **ci:** lint release scripts on Linux ([32653a2](https://github.com/IMXEren/prowl/commit/32653a2b065b93c36f271b813ad318d2fb3cf761))

### New Features

* add reusable browser automation service ([377de65](https://github.com/IMXEren/prowl/commit/377de651039346c2fa6b0bb5e8641713d99b731c))
* **deploy:** add the local container stack ([06645fb](https://github.com/IMXEren/prowl/commit/06645fbf2818ceb40655c7754ccb958b271c1c35))

## 1.0.0-dev.1 (2026-09-22)

### Bug Fixes

* **ci:** lint release scripts on Linux ([32653a2](https://github.com/IMXEren/prowl/commit/32653a2b065b93c36f271b813ad318d2fb3cf761))

### New Features

* add reusable browser automation service ([377de65](https://github.com/IMXEren/prowl/commit/377de651039346c2fa6b0bb5e8641713d99b731c))
* **deploy:** add the local container stack ([06645fb](https://github.com/IMXEren/prowl/commit/06645fbf2818ceb40655c7754ccb958b271c1c35))

# Changelog

All notable changes to Prowl are documented in this file. It is generated by
[semantic-release](https://github.com/semantic-release/semantic-release) from
[Conventional Commits](https://www.conventionalcommits.org/); edit it only
through release commits.
