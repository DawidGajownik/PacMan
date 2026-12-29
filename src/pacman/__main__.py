from pacman.main import main

if __name__ == "__main__":
    main()
    try:
        main()
    except Exception as e:
        print(e)
