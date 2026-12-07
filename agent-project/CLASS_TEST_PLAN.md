# Fast classroom test plan

Target: about 25 minutes for initial checks; reserve the remaining class for fixes and dance integration. These are time budgets, not guarantees. If a gate fails, stop downstream integration and capture evidence. Do not spend the whole class changing unrelated dependencies.

## Before class — each owner

- Run their independent tests and the integrated fake encounter.
- Bring the exact launch command, config, expected output, and a one-line pass condition.
- Prepare dependencies and files where possible; no first-time model downloads or audio classification installs.
- John prepares a two-way TCP-only test and laptop logs.
- King prepares front, side, and rear color patches, a camera-only detection test, and a way to save frames for troubleshooting.
- Grace prepares the full encounter runner and organizes the integration tests.
- Peter prepares the sound-direction, bark, short-step, and ultrasonic-stop tests.
- The dance and music adapter owner collects the original code and audio, checks duration, starting pose, and stop behavior, and prepares the performance test.

## Gates in agreed order

| Budget | Gate | Pass evidence | If it fails |
|---|---|---|---|
| 5 min | Communication | Both dogs exchange IDs/messages on classroom network; restart listener and reconnect | Record addresses/errors; check device isolation or instructor-approved alternate LAN |
| 5 min | Camera | Each dog detects partner patches from front/side/rear at chosen distance, logs found/lost | Change patch size/location/color; retain frames for home analysis |
| 5 min | Sound direction | Five alternating default barks; record detections and whether turning points toward caller | Record failures/distance/noise; sound-guided approach remains unproven |
| 5 min | Movement/stop | Bounded turn/step, obstacle stop, invalid-reading stop; no unbounded action queues | Fix motion adapter before encounter |
| 5 min | One encounter | A finds stationary B; stops at meeting distance; B sees A; both ready; one music source and both dances | Identify first failed state from logs |

After the normal path works, verify STOP during a step and during a dance; loss of Wi-Fi; and target disappearing during approach. Both dogs must stop appropriately and never restart dance automatically after reconnect. These may need extra class time beyond the initial budget.

## Log this, not just “works”

Date, dog ID, installed versions, config, test name, initial positions, expected result, actual result, pass/fail, error, evidence filename. Record sound detections out of five; do not turn one lucky response into a reliability claim.

## Physical setup

Quiet clear floor area, no stairs/drop-offs in the test space, both robots calibrated and batteries charged, camera/ultrasonic unobstructed, patches clear of joints, and sufficient spacing for the actual dance envelope. The ultrasonic module checks ahead; it is not full-body collision or cliff detection. Keep walking steps short until measured.

No hardware acceptance results exist yet. Home simulation validates logic, not acoustic performance, camera coverage, balance, braking, or dance clearance.
