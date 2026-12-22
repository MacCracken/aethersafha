# The client contract: a channel can be waited on now, and a client cannot tell when its last frame was read

**Status:** ✅ **CLOSED in 0.18.3 (2026-12-22)** — the contract is corrected, and both answers to the second point are in; see
**Resolution** at the end. Archived.
**Discovered:** 2026-12-21, by thoth 0.63.0, whose window is a setu client on aethersafha 0.18.2 and agnos 1.58.2.
**Severity:** Low. One line of a document is out of date; the second point has a workaround.

## 1 · A stale line

`docs/architecture/001-setu-client-contract.md:118` says that a channel fd cannot be waited on, and has clients poll. `epoll_wait` watches
channels from agnos 1.57.18, and the stdlib's `fd_wait_ready` uses it from cyrius 6.7.22. thoth waits that way: an idle window sleeps
until a record arrives.

## 2 · Leaving

The compositor reads a commit at its own next frame. A client that presents a last frame and exits takes the buffer with it, and if the
compositor has not looked yet, the window stays up showing the frame before. In QEMU at 2048 × 2048, with no GPU, a frame took 170 ms, and
thoth, which waited 150 ms, always lost its last one. It waits a second now, or until the window is closed.

Since a window outlives its client, that last frame is what the operator is left with. Either of these would remove the guess:

- say in the contract how long a client should keep its buffer after its last commit, or
- mark a window whose client is gone in its title bar, so that a client need not draw that itself.

## Resolution (0.18.3, 2026-12-22)

1. **The stale line is corrected,** after checking agnos 1.58.2's `epoll_wait` and cyrius 6.7.24's `fd_wait_ready`. The whole
   page was read against the code, and one more line was out of date: a client started with a `PWD` has it as its working
   directory since agnos 1.57.18. What an error costs a client is now said for agnos as well as for Linux.
2. **The contract says how long** ([§ 6](../../../architecture/001-setu-client-contract.md#6-leaving)): after the last COMMIT keep
   the connection and the buffer, and go on reading, until SETU_CLOSE, end of file, or 1 second. A commit is read by the end
   of the first whole frame after it, or one frame later behind a first present, and nothing tells the client so. That is at
   most three frame times, and three of the longest frames measured are 510 ms. thoth 0.63.0 already does this. (A Linux
   client that presents faster than the desktop draws waits 2 seconds.)
3. **The title bar says `(gone)`.** On agnos a client that has presented is now known to be gone at its first end of file, where
   it took 200 frames. On agnos 1.58.2 in QEMU thoth's `/quit` left its last frame under `thoth (gone)`. puka, which exits at
   once, left an earlier frame under `puka (gone)`.

The window itself still stays until the operator closes it, and a client's own `SETU_CLOSE` is still refused (roadmap D3).
