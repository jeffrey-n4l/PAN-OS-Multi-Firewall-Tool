"""python3 -m panos_runner        -> the GUI
python3 -m panos_runner --cli  -> the text menu (SSH commands only)"""
import sys

if "--cli" in sys.argv[1:]:
    from .runner import main
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Bye.")
else:
    from .gui import main
    main()
