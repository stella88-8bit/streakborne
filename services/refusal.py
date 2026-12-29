class Refusal(Exception):
	"""The game says no: a normal answer to the player, not a failure of the bot.

	Raising it inside a transaction cancels everything done there, and
	handlers/errors.py turns it into a reply. So no caller has to check for errors.
	"""

	def __init__(self, text, alert=True):
		super().__init__(text)
		self.text = text
		# True: a window with OK. False: a short note that fades away.
		self.alert = alert
