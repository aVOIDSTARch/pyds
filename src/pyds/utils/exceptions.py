# exceptions.py

""" User Defined Exceptions classes """

## User Defined Exception Classes

class LoaderError(Exception):      # the base for everything this module raises
  """ Raised when loading a file fails """

class RowError(LoaderError):       # "this one row is bad; skip it"
  """ Raised when parsing a row has issues """

class HeaderError(LoaderError):    # "this whole file is wrong; stop"
  """ Raised when the header of a file is incorrect in some way """
