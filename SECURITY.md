# Security

Please report vulnerabilities privately through a
[security advisory](https://github.com/ruuOnChain/101-Quant-Strategies/security/advisories/new), or by direct message to
[@RuuOnChain](https://x.com/RuuOnChain).

Worth reporting:

- `plan` producing an order larger than the limits it was given
- code execution through a data file or a report
- anything in the package that opens a network connection

`--source package.module:Factory` imports and runs that module by design. Only use sources you trust.

A strategy that loses money is not a vulnerability. A strategy that sees the future is a bug, so open a normal issue.
