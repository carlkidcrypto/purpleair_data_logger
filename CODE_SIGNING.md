# Code Signing Policy

Free code signing on Windows is provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

## Team Roles

- **Committers and Reviewers**: Repository maintainers of [`carlkidcrypto/purpleair_data_logger`](https://github.com/carlkidcrypto/purpleair_data_logger) ([@carlkidcrypto](https://github.com/carlkidcrypto)).
- **Approvers**: [@carlkidcrypto](https://github.com/carlkidcrypto).

## Build and Signing Process

- All signed Windows binaries (`PurpleAirDataLogger.exe`, `PurpleAirDataLogger-Windows-x64.exe`, `PurpleAirDataLogger-Windows-x64-Setup.exe`, and portable archives) are built exclusively from public source code on GitHub-hosted runners via [`.github/workflows/build_and_publish_desktop_apps.yml`](.github/workflows/build_and_publish_desktop_apps.yml).
- Unsigned build artifacts are uploaded as GitHub Actions artifacts and submitted to SignPath.io through `signpath/github-action-submit-signing-request` using origin verification.
- Signed release artifacts are published directly to [GitHub Releases](https://github.com/carlkidcrypto/purpleair_data_logger/releases).

## Privacy Policy

This program will **not** transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it (for example, PurpleAir API or local sensor queries, or telemetry written to user-configured sinks). No telemetry, analytics, or crash reports are collected or transmitted.

## License

`purpleair_data_logger` is open-source software licensed under the [MIT License](LICENSE).
