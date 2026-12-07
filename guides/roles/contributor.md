# Contributor

Anyone with a GitHub account, or without one until something is posted. There
is nothing to ask for before you help, and most of the work needs no rights.

| You have | You can |
|---|---|
| a few minutes | look for duplicates of a new issue, or make a report clearer |
| the game an issue is about | reproduce it and say exactly how: this is what most issues wait for |
| games of your own | playtest them with `/play` and say how far they got ([play](../playbooks/play.md)), or sweep them, and send the results. No agent is needed |
| an unusual machine (slow, ARM, another GPU) | test there what others cannot |
| an agent and time | take an issue that is `ready`, or find what stops the most games |
| knowledge of a console | review, write its documentation, propose an emulator |

How to send code or results:

```
cd repos/xbemu
gh repo fork --remote --remote-name fork      # once
git switch -c what-it-does                    # change it, and run its checks
git push -u fork what-it-does
gh pr create -R emuforge/xbemu
```

- A review from you counts. Say what you ran, on what, and what you saw. A
  member approves and merges.
- You cannot add labels. Say in a comment what you found ("reproduced on build
  x with y"), and a member labels it.
- To build an emulator of your own, propose it first
  ([new-emulator](../playbooks/new-emulator.md)). You can build all of it in
  your own account. An owner makes its place here when it is ready.
