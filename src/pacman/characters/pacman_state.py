# from requests import Response
#
#
# class PacManState:
#     """
#     Class for PacMan parameters for multiplayer.
#     Contains only parameters needed for render
#     """
#     def __init__(self) -> None:
#         """Initialization"""
#         self.mouth = 0.0
#         self.angle = 0.0
#         self.position = 0
#         self.initialized = False
#
#     def update_online(self, r: Response) -> None:
#         """Updated PacMan state"""
#         if isinstance(r, list):
#             self.mouth = r[0]
#             self.angle = r[1]
#             self.position = r[2]
#             self.initialized = True
#
#     def __str__(self) -> str:
#         """Nice string :)"""
#         return (f"PacManParams(mouth={self.mouth}, "
#                 f"angle={self.angle}, position={self.position})")
