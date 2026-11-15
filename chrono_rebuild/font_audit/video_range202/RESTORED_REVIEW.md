# Four completed, explicitly state-restored diagnostic runs

replay_scenes.py explicitly sets CC_LOAD_STATE for battle_visible, postshop_status, continue_open197 and save200_coldyes. The parser requires that declaration and hashes the specified state file. It then recognizes only the first post-initialization sequence08,07,05 with stable frame/PC/RA, PC80000080 and a consistent logged previous-register chain. This matches GPUfreeze(type0), whose source restores commands8 down through2; the diagnostic logs only8,7,5 from that loop. Other occurrences of PC80000080 or PC0 are not broadly excluded.

All four complete logs match this narrowly declared restore sequence. Tests reject undeclared restoration, changed frame/context, wrong ordering/prior registers and mismatchedPC. No malformed records or anomalies were found.

- Battle:2,431 records. Restored range26..242, then808 actual guarded range submissions with the same216-line interval.
- Status:1,208 records. Restored216-line interval; no new live07 submission during the retained run.
- Continue:1,208 records. Restored216-line interval; no new live07 submission during the retained run.
- Save confirmation:608 records. Restored216-line interval; no new live07 submission during the retained run.

Thus the last three runs show the restored range persisting while gameplay submits origins, not fresh game execution of a range constructor. Do not claim a new07 path was exercised. Mode values remain visible in each result, including restored values; no masking or clamping occurred.

A216-line active display window within a240-line progressive presentation is not a non-240p signal. Active content height, frontend output height and physical sync format are distinct. Physical PVM validation remains separate.
