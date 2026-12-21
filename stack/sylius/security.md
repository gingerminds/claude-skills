# Sylius — security

Sylius-specific dependency/advisory and configuration audit. Layered on `stack/symfony/security.md` (all of it applies: lockfile extraction, `composer audit`, Symfony line, production configuration, offline fallback) and the generic `gm:security` methodology. Assumes `stack/symfony/core.md` and `stack/sylius/core.md` are loaded. Consumed by `/gm:security`.

## Installed versions

```bash
# Sylius version and every Sylius package / plugin
php -r '$l=json_decode(file_get_contents("composer.lock"),true);
foreach(($l["packages"]??[]) as $p){
  if(stripos($p["name"],"sylius")!==false){
    $ab=!empty($p["abandoned"])?" [ABANDONED]":"";
    $pre=preg_match("#(alpha|beta|-rc|dev-)#i",$p["version"])?" [pre-release]":"";
    echo str_pad($p["name"],50)." ".$p["version"].$ab.$pre."\n";
  }
}'
```

## Advisories

- Sylius and its official plugins publish their advisories on **GitHub** (GHSA), relayed to packagist — `composer audit --locked` covers them. Offline, query packagist's advisory API for the Sylius packages (`https://packagist.org/api/security-advisories/?packages[]=sylius/sylius&packages[]=sylius/paypal-plugin…`) and the repository's advisories page (`https://github.com/Sylius/Sylius/security/advisories`).
- Check the **Sylius minor** against the release cycle in the official documentation: a minor out of security support is a finding on its own. **1.x** projects: say how far the minor is from the last supported 1.x and that the migration to 2.x is the long-term remediation (a project, not a patch).
- Third-party plugins (not `sylius/*`): many are small and unmaintained — flag the **abandoned** ones and those that block a Sylius/Symfony security upgrade through their constraints.

## Production configuration (on top of Symfony's)

- Admin path not left as a guessable default when the project's policy says otherwise; admin firewall with login throttling.
- API (`/api/v2`): enabled only when used (`sylius_api.enabled`), the admin API context protected, docs not public in prod unless intended.
- Payment gateway credentials stored through the gateway configuration / env vars, never in versioned code or fixtures; test gateways (`offline`, sandbox) not active on prod channels by accident.
- Fixtures never loaded in production (`sylius:fixtures:load` absent from the deployment).

## Sylius-specific remediation

```bash
composer update "sylius/*" --with-all-dependencies      # patch release within the current minor
```

- A Sylius minor/major upgrade: follow the official `UPGRADE-*.md` of each step (Sylius publishes one per minor), in order, with the DB-backup-first reminder before migrations; plugins checked for compatibility **before** the bump.
- 1.x → 2.x is a migration project (templates to Twig hooks, Semantic UI to Bootstrap, state machine, payments): give the plan and its size, don't present it as a quick fix.
