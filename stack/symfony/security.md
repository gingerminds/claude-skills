# Symfony — security

Symfony-specific dependency/advisory and configuration audit, API Platform included. Layered on top of the generic `gm:security` methodology (lockfile + audit, runner → host → offline escalation, prioritisation). Assumes `core.md` is loaded. Consumed by `/gm:security`.

## Extract installed versions from the lockfile

Works with zero network, host or runner:

```bash
# Symfony line (framework-bundle) and the Flex constraint
php -r '$l=json_decode(file_get_contents("composer.lock"),true);
foreach(array_merge($l["packages"]??[],$l["packages-dev"]??[]) as $p)
  if($p["name"]==="symfony/framework-bundle") echo $p["version"],"\n";'
php -r '$c=json_decode(file_get_contents("composer.json"),true); echo $c["extra"]["symfony"]["require"]??"(no extra.symfony.require)","\n";'

# Symfony components, API Platform and bundles + versions + abandoned/pre-release flags
php -r '$l=json_decode(file_get_contents("composer.lock"),true);
foreach(($l["packages"]??[]) as $p){
  if(preg_match("#^(symfony|api-platform|doctrine|twig)/|-bundle$#",$p["name"])){
    $ab=!empty($p["abandoned"])?" [ABANDONED]":"";
    $pre=preg_match("#(alpha|beta|-rc|dev-)#i",$p["version"])?" [pre-release]":"";
    echo str_pad($p["name"],45)." ".$p["version"].$ab.$pre."\n";
  }
}'
```

## Symfony tooling

Symfony, API Platform and most bundles publish their advisories to the **PHP Security Advisories Database** (FriendsOfPHP) and GitHub, both read by packagist — so `composer audit` covers them:

```bash
composer audit --locked              # every package of composer.lock against packagist's advisories
symfony check:security               # Symfony CLI, same database, when the CLI is installed
```

- Check the **Symfony line** against the maintained versions: a line past its end of security support (a non-LTS minor stops receiving fixes a few months after the next one ships; an LTS lasts years — read the dates, don't assume) is itself a finding regardless of named CVEs. Source: `https://symfony.com/releases` (JSON: `https://symfony.com/releases.json`, per line `https://symfony.com/releases/<x.y>.json`).
- All `symfony/*` components of one project must be on the same minor (Flex `extra.symfony.require`); a component left behind is a finding.
- Same check for **API Platform** (the installed major still maintained?) and for bundles that are **abandoned** (no security coverage — a standing risk, not a one-off CVE).

## Production configuration

Read the repository (and the server read-only when the caller has access) for:

- `APP_ENV=prod` and `APP_DEBUG=0` (or unset) in production; `composer install --no-dev --optimize-autoloader` in the deployment.
- Dev bundles (`WebProfilerBundle`, `DebugBundle`, `MakerBundle`) registered for `dev`/`test` only in `config/bundles.php` and in `require-dev`; the routes `/_profiler` and `/_wdt` unreachable in prod.
- `APP_SECRET` and credentials **not** in a versioned `.env` (it holds defaults only); `.env.local`, `.env.*.local` git-ignored; secrets vault decryption key (`config/secrets/prod/prod.decrypt.private.php`) never committed.
- `security.yaml`: password hasher `auto`, login throttling on form logins, `access_control` not left wide open, no firewall with `security: false` on more than the dev assets pattern.
- CORS (`nelmio_cors`): no `allow_origin: ['*']` together with credentials.
- API Platform: the docs/GraphQL playground (`/api/docs`, GraphiQL) disabled or protected in prod when the API isn't public; `maximum_items_per_page` bounded.
- Trusted proxies / hosts set when behind a reverse proxy (`trusted_proxies`, `trusted_hosts`).

## Offline fallback — cross-reference the advisories (WebFetch)

When `composer audit` can't run (no shell network), cross-reference the versions extracted from `composer.lock` against:

```
WebFetch https://packagist.org/api/security-advisories/?packages[]=symfony/http-kernel&packages[]=symfony/security-http
                                                    → advisories per package, with affected version ranges
WebFetch https://symfony.com/blog/category/security-advisories   → Symfony advisories (CVE + fixed versions)
WebFetch https://symfony.com/releases.json                        → maintained lines, end-of-life dates
```

Batch the packages of the lockfile into the packagist query (several `packages[]=` per call). For each package, installed version inside an affected range ⇒ **vulnerable**. Say which packages were actually checked; don't claim full coverage from a partial query.

## Symfony-specific remediation

```bash
composer update "symfony/*" --with-all-dependencies          # patch release within the current line
composer update "api-platform/*" --with-all-dependencies     # same for API Platform
composer require vendor/bundle:^X.Y                           # bump a bundle to the fixed version
```

- Changing the Symfony minor/major: update `extra.symfony.require` first, then `composer update "symfony/*" -W`, then `composer recipes:update` for the changed recipes; clear cache and run the test suite.
- Leaving an EOL line (e.g. 6.4 → 7.4, 7.4 → 8.x): fix the **deprecations** first (`bin/console debug:container --deprecations`, the PHPUnit bridge report), use Rector's Symfony sets (`withComposerBased(symfony: true)`), then bump — give the ordered steps with the DB-backup-first reminder when migrations follow.
- An abandoned bundle → replace, fork-and-patch, or remove — with the trade-offs.
- A configuration finding → the exact file and the corrected snippet.
- For an AssetMapper project, there's no npm tree in production; for an **Encore** project the npm tree is build-time — flag its findings as Low real risk and say why, but still run the audit.
