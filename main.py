"""Windows desktop entry point for AirHarp."""

import argparse
from time import monotonic, sleep

import cv2
import numpy as np

from renderer import draw
from synth import Audio
from tracker import Pipeline, detector


def main() -> None:
    """Parse device options and keep all HighGUI work on the main thread."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=480)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--device", type=int)
    parser.add_argument("--rate", type=int, choices=(44100, 48000), default=48000)
    parser.add_argument("--block", type=int, choices=(128, 256, 512, 1024), default=256)
    modes = parser.add_mutually_exclusive_group()
    for name in ["devices", "check-model", "test-audio"]:
        modes.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    cv2.setNumThreads(1)
    if args.devices:
        import sounddevice as sd

        print(sd.query_devices())
        return
    if args.check_model:
        import mediapipe as mp

        with detector() as task:
            image = mp.Image(
                image_format=mp.ImageFormat.SRGB, data=np.zeros((480, 640, 3), np.uint8)
            )
            result = task.detect_for_video(image, 1)
            print("VIDEO graph OK, blank-frame hands", len(result.hand_landmarks))
        return
    audio = Audio(args.rate, args.block, args.device)
    pipe = Pipeline(args.camera, args.width, args.height, args.fps, audio)
    audio.process.start()
    try:
        start = monotonic()
        while audio.info == "Starting audio":
            audio.poll()
            if monotonic() - start > 15:
                raise TimeoutError("Audio startup timed out")
            sleep(0.01)
        print(audio.info)
        if args.test_audio:
            audio.play([(60, 0.55)])
            for _ in range(200):
                sleep(0.01)
                audio.poll()
            print("Output test finished", audio.info)
            return
        for thread in pipe.threads:
            thread.start()
        name = "AirHarp"
        cv2.namedWindow(name, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow(name, 1072, 600)
        splash = np.full((600, 1072, 3), (21, 15, 14), np.uint8)
        cv2.putText(
            splash,
            "AirHarp   /   Starting camera and tracker",
            (235, 300),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.85,
            (186, 245, 105),
            1,
            cv2.LINE_AA,
        )
        cv2.imshow(name, splash)
        video = True
        last = monotonic()
        while True:
            tick = monotonic()
            if not pipe.errors.empty():
                raise RuntimeError(pipe.errors.get())
            audio.poll()
            scene = pipe.scene
            if scene:
                last = scene.stamp
                cv2.imshow(name, draw(scene, audio.info, audio.dropped, video))
            if tick - last > 15:
                raise TimeoutError("No tracking updates in 15 seconds")
            key = cv2.waitKey(1) & 255
            if (
                key in (27, ord("q"))
                or cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) < 1
            ):
                break
            if key in (ord("u"), ord("c")):
                pipe.commands.put("clear" if key == ord("c") else "undo")
            if key == ord("v"):
                video = not video
            if key == 32:
                audio.play([(60, 0.6)])
            sleep(max(0, 1 / 60 - (monotonic() - tick)))
    finally:
        pipe.close()
        audio.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
