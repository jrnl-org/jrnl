<!--
Copyright © 2012-2023 jrnl contributors
License: https://www.gnu.org/licenses/gpl-3.0.html
-->

# Uninstall jrnl and remove data

Uninstalling `jrnl` doesn't delete your journals or your configuration file.
If you install it again and the first-run setup points to the same journal
path, your old entries show up again.

## Deleting your journal data

1. While `jrnl` is still installed, run `jrnl --list`. It prints the path of
   your configuration file and of each journal.
2. Back up anything you want to keep.
3. Delete each journal file or folder from that list.
4. Delete the configuration file. If you have an old `~/.jrnl_config` file
   from an earlier version, delete it too.
5. If you stored passwords of encrypted journals in your
   [keychain](encryption.md#storing-passwords-in-your-keychain), remove every
   `jrnl` entry from it. There is one for each journal, with the journal name
   as the account or user name.

If you already removed `jrnl` or its configuration file, look for the default
journal at `~/.local/share/jrnl/journal.txt`, or in `$XDG_DATA_HOME/jrnl/` if
you have that variable set.

## Uninstalling jrnl

Remove the package with the same tool you used to install it, for example:

``` sh
pipx uninstall jrnl
```

To start over without deleting anything, move the configuration file somewhere
else instead, and also `~/.jrnl_config` if you still have it, because `jrnl`
falls back to that file. The next time you run `jrnl`, the first-run setup asks
for a journal path: choose a new one. You can also keep both setups with an
[alternate configuration](advanced.md#using-an-alternate-config).
