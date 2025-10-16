
Enter URL to convert: https://devilman.fandom.com/wiki/Devilman
Traceback (most recent call last):
  File "/home/arquimia/gitLearning/Git testing/convert2md/html_to_md.py", line 239, in <module>
    main()
  File "/home/arquimia/gitLearning/Git testing/convert2md/html_to_md.py", line 228, in main
    guidelines = interactive_guidelines()
                 ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/arquimia/gitLearning/Git testing/convert2md/html_to_md.py", line 183, in interactive_guidelines
    print("\n\U0001f3af Cleaning Guidelines (press Enter to skip)")
UnicodeEncodeError: 'latin-1' codec can't encode character '\U0001f3af' in position 1: ordinal not in range(256)